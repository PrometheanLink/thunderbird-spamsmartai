"""
Classification Service
Enhanced AI-powered email classification with learning
"""

import logging
import json
from typing import Dict, Any, Optional, List, Tuple
from sqlalchemy.ext.asyncio import AsyncSession

from app.ml.ollama_client import OllamaClient
from app.ml.embedding_generator import EmbeddingGenerator
from app.services.pattern_service import PatternService
from app.services.sender_service import SenderService
from app.models import Email, Classification, Sender
from app.core.id_generator import generate_classification_id
from app.core.constants import PriorityLevel, Thresholds

logger = logging.getLogger(__name__)


class ClassificationService:
    """
    Enhanced email classification service

    Orchestrates:
    - Ollama LLM classification
    - Semantic embedding generation
    - Pattern matching from learned patterns
    - Sender reputation signals
    - Confidence-based decision making with fallback to rule-based
    """

    def __init__(
        self,
        db: AsyncSession,
        ollama_client: Optional[OllamaClient] = None,
        embedding_generator: Optional[EmbeddingGenerator] = None
    ):
        self.db = db
        self.ollama_client = ollama_client or OllamaClient()
        self.embedding_generator = embedding_generator or EmbeddingGenerator()
        self.pattern_service = PatternService(db)
        self.sender_service = SenderService(db)

    async def classify_email(
        self,
        email: Email,
        analysis_id: str,
        requested_outputs: Dict[str, bool]
    ) -> Classification:
        """
        Classify email using AI + patterns + sender reputation

        Process:
        1. Check sender reputation (fast prefilter)
        2. Generate semantic embedding
        3. Match learned patterns
        4. Query Ollama LLM (with fallback to rules)
        5. Combine signals with weighted confidence
        6. Create classification record
        """
        flags = {
            "used_fallback_rules": False,
            "partial_results": False,
            "degraded_mode": False
        }

        diagnostics = {
            "pattern_matches": 0,
            "similar_emails_found": 0,
            "model_used": None,
            "embedding_model": None
        }

        # 1. Get sender reputation
        sender = await self.sender_service.get_or_create_sender(
            email_address=email.from_address,
            domain=email.from_domain,
            display_name=email.from_display_name
        )

        # Fast spam prefilter: if sender is blacklisted or auto-blocked
        if sender.user_blacklisted or sender.auto_blocked:
            return await self._create_spam_classification(
                email=email,
                analysis_id=analysis_id,
                sender=sender,
                reason="Sender is blacklisted or auto-blocked",
                flags=flags,
                diagnostics=diagnostics
            )

        # Fast whitelist: if sender is whitelisted, reduce spam checking
        trust_boost = 0.3 if sender.user_whitelisted else 0.0

        # 2. Generate embedding (async, non-blocking)
        embedding = None
        try:
            embedding = self.embedding_generator.generate_embedding(
                subject=email.subject or "",
                body=email.body_plain or ""
            )
            if embedding:
                email.embedding = embedding
                email.embedding_model = self.embedding_generator.model_name
                diagnostics["embedding_model"] = self.embedding_generator.model_name
        except Exception as e:
            logger.warning(f"Embedding generation failed: {e}")

        # 3. Match patterns
        pattern_matches = await self.pattern_service.match_patterns(email)
        diagnostics["pattern_matches"] = len(pattern_matches)

        # Aggregate pattern signals
        pattern_category_votes = {}
        pattern_spam_score = 0.0
        pattern_priority_votes = {}

        for pattern, confidence in pattern_matches:
            if pattern.category_id:
                pattern_category_votes[pattern.category_id] = pattern_category_votes.get(pattern.category_id, 0.0) + confidence

            if pattern.spam_indicator:
                pattern_spam_score += confidence * 0.5  # Weight spam patterns

            if pattern.priority_indicator:
                pattern_priority_votes[pattern.priority_indicator] = pattern_priority_votes.get(pattern.priority_indicator, 0.0) + confidence

        # 4. Query Ollama LLM (with fallback)
        llm_result = None
        try:
            # Check Ollama health first (fast fail)
            is_healthy = await self.ollama_client.health_check()

            if is_healthy:
                email_data = {
                    "from": email.from_address,
                    "subject": email.subject or "",
                    "body_plain": email.body_plain or ""
                }
                llm_result = await self.ollama_client.classify_email(email_data)
                if llm_result:
                    diagnostics["model_used"] = self.ollama_client.model
        except Exception as e:
            logger.warning(f"Ollama classification failed: {e}")

        # 5. Combine signals
        if llm_result:
            # AI mode: use LLM + patterns + sender
            category_id, category_confidence = self._combine_category_signals(
                llm_category=llm_result.get("category"),
                llm_confidence=llm_result.get("category_confidence", 0.5),
                pattern_votes=pattern_category_votes,
                sender_category=sender.last_category_id,
                sender_consistency=sender.category_consistency
            )

            spam_score = self._combine_spam_signals(
                llm_score=llm_result.get("spam_score", 0.0),
                pattern_score=pattern_spam_score,
                sender_trust=sender.trust_score,
                trust_boost=trust_boost
            )

            priority_level, priority_score = self._combine_priority_signals(
                llm_level=llm_result.get("priority_level"),
                llm_score=llm_result.get("priority_score", 0.5),
                pattern_votes=pattern_priority_votes
            )

            reasoning = llm_result.get("reasoning", "AI classification")
            spam_reason = llm_result.get("spam_reason", "")

        else:
            # Fallback mode: rules + patterns + sender
            flags["used_fallback_rules"] = True
            flags["degraded_mode"] = True

            category_id, category_confidence = self._fallback_category(pattern_category_votes, sender)
            spam_score = self._fallback_spam_score(pattern_spam_score, sender, trust_boost)
            priority_level, priority_score = self._fallback_priority(pattern_priority_votes)

            reasoning = "Rule-based fallback classification"
            spam_reason = "Insufficient data for AI classification"

        # Determine spam status
        is_spam = spam_score >= Thresholds.SPAM_LIKELY_THRESHOLD
        auto_blocked = spam_score >= Thresholds.SPAM_AUTO_BLOCK_THRESHOLD

        # Update sender statistics
        await self.sender_service.record_email(
            sender=sender,
            is_spam=is_spam,
            category_id=category_id
        )

        # 6. Create classification
        classification = Classification(
            id=generate_classification_id(),
            email_id=email.id,
            analysis_id=analysis_id,
            category_id=category_id,
            category_confidence=category_confidence,
            spam_score=spam_score,
            is_spam=is_spam,
            spam_reason=spam_reason or ("Likely spam" if is_spam else "Appears legitimate"),
            spam_auto_blocked=auto_blocked,
            priority_level=priority_level,
            priority_score=priority_score,
            priority_factors=json.dumps([]),  # Phase 3: detailed factors
            actions=json.dumps([]),  # Phase 3: action extraction
            auto_reply_suggestion=None,  # Phase 3: reply generation
            model_used=diagnostics["model_used"] or "fallback_rules",
            embedding_model=diagnostics["embedding_model"],
            used_fallback_rules=flags["used_fallback_rules"],
            partial_results=flags["partial_results"],
            processing_ms=0  # Set by caller
        )

        return classification

    async def _create_spam_classification(
        self,
        email: Email,
        analysis_id: str,
        sender: Sender,
        reason: str,
        flags: Dict[str, bool],
        diagnostics: Dict[str, Any]
    ) -> Classification:
        """Create spam classification for blacklisted senders"""
        return Classification(
            id=generate_classification_id(),
            email_id=email.id,
            analysis_id=analysis_id,
            category_id=None,
            category_confidence=0.0,
            spam_score=1.0,
            is_spam=True,
            spam_reason=reason,
            spam_auto_blocked=True,
            priority_level=PriorityLevel.LOW,
            priority_score=0.0,
            priority_factors=json.dumps([]),
            actions=json.dumps([]),
            auto_reply_suggestion=None,
            model_used="sender_reputation",
            embedding_model=None,
            used_fallback_rules=True,
            partial_results=False,
            processing_ms=0
        )

    def _combine_category_signals(
        self,
        llm_category: Optional[str],
        llm_confidence: float,
        pattern_votes: Dict[str, float],
        sender_category: Optional[str],
        sender_consistency: float
    ) -> Tuple[Optional[str], float]:
        """Combine category signals with weighted confidence"""
        # Weight: LLM 60%, Patterns 30%, Sender 10%
        if not llm_category and not pattern_votes:
            return ("cat_personal", 0.4)  # Default

        # Start with LLM prediction
        if llm_category:
            category = llm_category
            confidence = llm_confidence * 0.6

            # Boost if patterns agree
            if pattern_votes.get(category, 0) > 0.3:
                confidence += 0.2

            # Boost if sender consistent
            if sender_category == category and sender_consistency > 0.7:
                confidence += 0.1

            return (category, min(confidence, 1.0))

        # Fallback to pattern votes
        if pattern_votes:
            top_category = max(pattern_votes, key=pattern_votes.get)
            return (top_category, min(pattern_votes[top_category], 0.8))

        return ("cat_personal", 0.4)

    def _combine_spam_signals(
        self,
        llm_score: float,
        pattern_score: float,
        sender_trust: float,
        trust_boost: float
    ) -> float:
        """Combine spam signals"""
        # Weight: LLM 50%, Patterns 20%, Sender 30%
        combined = (llm_score * 0.5) + (pattern_score * 0.2) + ((1.0 - sender_trust) * 0.3)

        # Apply trust boost for whitelisted senders
        combined = max(0.0, combined - trust_boost)

        return min(combined, 1.0)

    def _combine_priority_signals(
        self,
        llm_level: Optional[str],
        llm_score: float,
        pattern_votes: Dict[str, float]
    ) -> Tuple[str, float]:
        """Combine priority signals"""
        if llm_level:
            return (llm_level, llm_score)

        if pattern_votes:
            top_priority = max(pattern_votes, key=pattern_votes.get)
            return (top_priority, pattern_votes[top_priority])

        return (PriorityLevel.MEDIUM, 0.5)

    def _fallback_category(
        self,
        pattern_votes: Dict[str, float],
        sender: Sender
    ) -> Tuple[Optional[str], float]:
        """Fallback category classification"""
        if pattern_votes:
            top_category = max(pattern_votes, key=pattern_votes.get)
            return (top_category, min(pattern_votes[top_category], 0.7))

        if sender.last_category_id and sender.category_consistency > 0.5:
            return (sender.last_category_id, 0.6)

        return ("cat_personal", 0.4)

    def _fallback_spam_score(
        self,
        pattern_score: float,
        sender: Sender,
        trust_boost: float
    ) -> float:
        """Fallback spam scoring"""
        # Use sender reputation + patterns
        spam_score = (sender.spam_rate * 0.7) + (pattern_score * 0.3)
        spam_score = max(0.0, spam_score - trust_boost)
        return min(spam_score, 1.0)

    def _fallback_priority(
        self,
        pattern_votes: Dict[str, float]
    ) -> Tuple[str, float]:
        """Fallback priority classification"""
        if pattern_votes:
            top_priority = max(pattern_votes, key=pattern_votes.get)
            return (top_priority, pattern_votes[top_priority])

        return (PriorityLevel.MEDIUM, 0.5)
