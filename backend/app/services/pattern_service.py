"""
Pattern Service
Extracts, stores, and matches learned patterns from user feedback
"""

import json
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_

from app.models import Pattern, Feedback, Email
from app.core.id_generator import generate_pattern_id
from app.core.constants import LearningConfig

logger = logging.getLogger(__name__)


class PatternService:
    """
    Service for managing learned patterns

    Responsibilities:
    - Extract patterns from user feedback
    - Match patterns against new emails
    - Update pattern confidence based on accuracy
    - Prune low-performing patterns
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def extract_patterns_from_feedback(
        self,
        feedback: Feedback,
        email: Email
    ) -> List[Pattern]:
        """
        Extract learnable patterns from user feedback

        Returns list of Pattern objects (not yet committed to DB)
        """
        patterns = []

        # Extract sender domain pattern
        if email.from_domain and feedback.corrected_category_id:
            domain_pattern = await self._find_or_create_sender_domain_pattern(
                domain=email.from_domain,
                category_id=feedback.corrected_category_id,
                spam_indicator=feedback.corrected_spam,
                priority_indicator=feedback.corrected_priority_level
            )
            patterns.append(domain_pattern)

        # Extract subject keyword patterns
        if email.subject and feedback.corrected_category_id:
            keyword_patterns = await self._extract_subject_keywords(
                subject=email.subject,
                category_id=feedback.corrected_category_id,
                priority_indicator=feedback.corrected_priority_level
            )
            patterns.extend(keyword_patterns)

        # Extract body theme patterns
        if email.body_plain and len(email.body_plain) > 50:
            theme_pattern = await self._extract_body_theme(
                body=email.body_plain,
                category_id=feedback.corrected_category_id,
                spam_indicator=feedback.corrected_spam
            )
            if theme_pattern:
                patterns.append(theme_pattern)

        logger.info(f"Extracted {len(patterns)} patterns from feedback {feedback.id}")
        return patterns

    async def _find_or_create_sender_domain_pattern(
        self,
        domain: str,
        category_id: Optional[str],
        spam_indicator: Optional[bool],
        priority_indicator: Optional[str]
    ) -> Pattern:
        """Find existing sender_domain pattern or create new one"""
        pattern_data = json.dumps({"domain": domain})

        # Check if pattern exists
        result = await self.db.execute(
            select(Pattern).where(
                and_(
                    Pattern.type == "sender_domain",
                    Pattern.pattern_data == pattern_data,
                    Pattern.category_id == category_id
                )
            )
        )
        existing = result.scalar_one_or_none()

        if existing:
            # Reinforce existing pattern
            return existing

        # Create new pattern
        return Pattern(
            id=generate_pattern_id(),
            type="sender_domain",
            pattern_data=pattern_data,
            category_id=category_id,
            spam_indicator=spam_indicator if spam_indicator is not None else False,
            priority_indicator=priority_indicator,
            confidence_weight=LearningConfig.INITIAL_PATTERN_CONFIDENCE,
            match_count=0,
            correct_count=0,
            incorrect_count=0,
            last_matched=None
        )

    async def _extract_subject_keywords(
        self,
        subject: str,
        category_id: str,
        priority_indicator: Optional[str]
    ) -> List[Pattern]:
        """Extract significant keywords from subject"""
        patterns = []

        # Simple keyword extraction (Phase 2: can enhance with NLP)
        keywords = self._extract_significant_words(subject, min_length=4)

        for keyword in keywords[:3]:  # Limit to top 3 keywords
            pattern_data = json.dumps({"keyword": keyword.lower()})

            # Check if exists
            result = await self.db.execute(
                select(Pattern).where(
                    and_(
                        Pattern.type == "subject_keyword",
                        Pattern.pattern_data == pattern_data,
                        Pattern.category_id == category_id
                    )
                )
            )
            existing = result.scalar_one_or_none()

            if existing:
                patterns.append(existing)
            else:
                patterns.append(Pattern(
                    id=generate_pattern_id(),
                    type="subject_keyword",
                    pattern_data=pattern_data,
                    category_id=category_id,
                    spam_indicator=False,
                    priority_indicator=priority_indicator,
                    confidence_weight=LearningConfig.INITIAL_PATTERN_CONFIDENCE,
                    match_count=0,
                    correct_count=0,
                    incorrect_count=0,
                    last_matched=None
                ))

        return patterns

    async def _extract_body_theme(
        self,
        body: str,
        category_id: Optional[str],
        spam_indicator: Optional[bool]
    ) -> Optional[Pattern]:
        """Extract theme from email body (placeholder for Phase 2 enhancement)"""
        # Phase 2: Use embeddings or topic modeling
        # For now, skip body theme extraction (too complex for simple rules)
        return None

    def _extract_significant_words(self, text: str, min_length: int = 4) -> List[str]:
        """Extract significant words from text"""
        # Simple extraction: words longer than min_length, not common stop words
        stop_words = {
            "that", "this", "with", "from", "have", "been", "will", "your",
            "there", "their", "about", "would", "which", "could", "should"
        }

        words = text.lower().split()
        significant = []

        for word in words:
            # Clean punctuation
            word = word.strip(",.!?;:\"'()[]{}").strip()

            if len(word) >= min_length and word not in stop_words and word.isalpha():
                significant.append(word)

        return significant

    async def match_patterns(
        self,
        email: Email,
        category_id: Optional[str] = None,
        spam_prediction: Optional[bool] = None,
        priority_prediction: Optional[str] = None
    ) -> List[tuple[Pattern, float]]:
        """
        Find patterns that match the email

        Returns list of (Pattern, match_score) tuples
        """
        matches = []

        # Match sender domain patterns
        if email.from_domain:
            domain_matches = await self._match_sender_domain(email.from_domain)
            matches.extend(domain_matches)

        # Match subject keyword patterns
        if email.subject:
            keyword_matches = await self._match_subject_keywords(email.subject)
            matches.extend(keyword_matches)

        # Sort by confidence (highest first)
        matches.sort(key=lambda x: x[1], reverse=True)

        logger.debug(f"Found {len(matches)} pattern matches for email {email.id}")
        return matches

    async def _match_sender_domain(self, domain: str) -> List[tuple[Pattern, float]]:
        """Match sender domain patterns"""
        pattern_data = json.dumps({"domain": domain})

        result = await self.db.execute(
            select(Pattern).where(
                and_(
                    Pattern.type == "sender_domain",
                    Pattern.pattern_data == pattern_data
                )
            )
        )
        patterns = result.scalars().all()

        # Return patterns with their confidence as match score
        return [(p, p.confidence_weight) for p in patterns]

    async def _match_subject_keywords(self, subject: str) -> List[tuple[Pattern, float]]:
        """Match subject keyword patterns"""
        keywords = self._extract_significant_words(subject, min_length=4)
        matches = []

        for keyword in keywords:
            pattern_data = json.dumps({"keyword": keyword.lower()})

            result = await self.db.execute(
                select(Pattern).where(
                    and_(
                        Pattern.type == "subject_keyword",
                        Pattern.pattern_data == pattern_data
                    )
                )
            )
            patterns = result.scalars().all()

            for pattern in patterns:
                matches.append((pattern, pattern.confidence_weight * 0.7))  # Lower weight for keywords

        return matches

    async def update_pattern_accuracy(
        self,
        pattern: Pattern,
        was_correct: bool
    ) -> Pattern:
        """
        Update pattern confidence based on whether prediction was correct

        Confidence adjustment rules:
        - Correct: +0.05 (max 0.95)
        - Incorrect: -0.03 (min 0.30)
        """
        pattern.match_count += 1
        pattern.last_matched = datetime.utcnow()

        if was_correct:
            pattern.correct_count += 1
            # Increase confidence (max 0.95)
            pattern.confidence_weight = min(
                pattern.confidence_weight + LearningConfig.CONFIDENCE_INCREASE,
                LearningConfig.MAX_PATTERN_CONFIDENCE
            )
        else:
            pattern.incorrect_count += 1
            # Decrease confidence (min 0.30)
            pattern.confidence_weight = max(
                pattern.confidence_weight - LearningConfig.CONFIDENCE_DECREASE,
                LearningConfig.MIN_PATTERN_CONFIDENCE
            )

        logger.debug(
            f"Updated pattern {pattern.id}: "
            f"confidence={pattern.confidence_weight:.2f}, "
            f"accuracy={pattern.accuracy:.1f}%"
        )

        return pattern

    async def prune_low_performing_patterns(self, min_accuracy: float = 0.4) -> int:
        """
        Remove patterns with low accuracy (if they have enough matches to judge)

        Returns number of patterns pruned
        """
        min_matches = 10  # Need at least 10 matches to judge

        result = await self.db.execute(
            select(Pattern).where(
                and_(
                    Pattern.match_count >= min_matches,
                    (Pattern.correct_count * 1.0 / Pattern.match_count) < min_accuracy
                )
            )
        )
        low_performers = result.scalars().all()

        count = 0
        for pattern in low_performers:
            await self.db.delete(pattern)
            count += 1

        if count > 0:
            await self.db.commit()
            logger.info(f"Pruned {count} low-performing patterns")

        return count
