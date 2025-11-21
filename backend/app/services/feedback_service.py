"""
Feedback Service
Coordinates the learning process from user corrections
"""

import json
import logging
import time
from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import Feedback, Email, Classification, Sender, Pattern
from app.core.id_generator import generate_feedback_id
from app.services.pattern_service import PatternService
from app.services.sender_service import SenderService

logger = logging.getLogger(__name__)


class FeedbackService:
    """
    Service for processing user feedback and coordinating learning

    Responsibilities:
    - Store user corrections
    - Coordinate pattern extraction
    - Update sender reputation
    - Update pattern confidence
    - Return learning metrics
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.pattern_service = PatternService(db)
        self.sender_service = SenderService(db)

    async def submit_feedback(
        self,
        email_id: str,
        analysis_id: str,
        corrections: Dict[str, Any],
        notes: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process user feedback and learn from it

        Returns:
            Dictionary with feedback_id, learning metrics, and extracted patterns
        """
        start_time = time.time()

        # Fetch email and classification
        email = await self._get_email(email_id)
        classification = await self._get_classification(analysis_id)

        if not email:
            raise ValueError(f"Email not found: {email_id}")
        if not classification:
            raise ValueError(f"Classification not found: {analysis_id}")

        # Create feedback record
        feedback = Feedback(
            id=generate_feedback_id(),
            email_id=email_id,
            analysis_id=analysis_id,
            user_id=user_id,
            corrected_category_id=corrections.get("category_id"),
            corrected_spam=corrections.get("is_spam"),
            corrected_priority_level=corrections.get("priority_level"),
            actions_adjusted=json.dumps(corrections.get("actions", [])) if corrections.get("actions") else None,
            auto_reply_used=corrections.get("auto_reply_used"),
            notes=notes
        )

        self.db.add(feedback)

        # Track what was learned
        learning_metrics = {
            "patterns_extracted": 0,
            "patterns_reinforced": 0,
            "patterns_weakened": 0,
            "sender_reputation_updated": False
        }

        extracted_patterns = []

        # 1. Extract and store new patterns
        patterns = await self.pattern_service.extract_patterns_from_feedback(feedback, email)

        for pattern in patterns:
            # Check if pattern already exists
            existing = await self._find_existing_pattern(pattern)

            if existing:
                # Reinforce existing pattern
                existing.match_count += 1
                existing.correct_count += 1
                existing.confidence_weight = min(existing.confidence_weight + 0.05, 0.95)
                learning_metrics["patterns_reinforced"] += 1
                logger.debug(f"Reinforced pattern {existing.id}")
            else:
                # Add new pattern
                self.db.add(pattern)
                learning_metrics["patterns_extracted"] += 1
                extracted_patterns.append({
                    "type": pattern.type,
                    "data": json.loads(pattern.pattern_data),
                    "confidence": pattern.confidence_weight
                })
                logger.debug(f"Extracted new pattern {pattern.id}: {pattern.type}")

        # 2. Update patterns that made predictions (if they were wrong)
        await self._update_pattern_accuracy(classification, feedback)

        # 3. Update sender reputation
        sender = await self._get_sender(email.from_address)
        if sender:
            was_spam_before = classification.is_spam
            is_spam_now = feedback.corrected_spam if feedback.corrected_spam is not None else was_spam_before

            await self.sender_service.update_from_feedback(
                sender=sender,
                was_spam_before=was_spam_before,
                is_spam_now=is_spam_now,
                category_id=feedback.corrected_category_id
            )

            learning_metrics["sender_reputation_updated"] = True

        # Commit all changes
        await self.db.commit()

        processing_ms = int((time.time() - start_time) * 1000)

        logger.info(
            f"Processed feedback {feedback.id}: "
            f"{learning_metrics['patterns_extracted']} new patterns, "
            f"{learning_metrics['patterns_reinforced']} reinforced, "
            f"took {processing_ms}ms"
        )

        return {
            "feedback_id": feedback.id,
            "status": "success",
            "message": "Feedback processed successfully",
            "learning_metrics": learning_metrics,
            "extracted_patterns": extracted_patterns,
            "processing_ms": processing_ms
        }

    async def _get_email(self, email_id: str) -> Optional[Email]:
        """Fetch email by ID"""
        result = await self.db.execute(
            select(Email).where(Email.id == email_id)
        )
        return result.scalar_one_or_none()

    async def _get_classification(self, analysis_id: str) -> Optional[Classification]:
        """Fetch classification by analysis ID"""
        result = await self.db.execute(
            select(Classification).where(Classification.analysis_id == analysis_id)
        )
        return result.scalar_one_or_none()

    async def _get_sender(self, email_address: str) -> Optional[Sender]:
        """Fetch sender by email address"""
        result = await self.db.execute(
            select(Sender).where(Sender.email_address == email_address)
        )
        return result.scalar_one_or_none()

    async def _find_existing_pattern(self, pattern: Pattern) -> Optional[Pattern]:
        """Check if pattern already exists"""
        result = await self.db.execute(
            select(Pattern).where(
                Pattern.type == pattern.type,
                Pattern.pattern_data == pattern.pattern_data,
                Pattern.category_id == pattern.category_id
            )
        )
        return result.scalar_one_or_none()

    async def _update_pattern_accuracy(
        self,
        classification: Classification,
        feedback: Feedback
    ):
        """
        Update accuracy of patterns that contributed to the classification

        Compare classification results with user corrections to determine if patterns were correct
        """
        # Check category prediction
        if feedback.corrected_category_id and classification.category_id:
            category_correct = (feedback.corrected_category_id == classification.category_id)

            # Find patterns that might have contributed to category prediction
            # (This is a simplified version - Phase 3 can add pattern tracking to classifications)
            logger.debug(f"Category prediction was {'correct' if category_correct else 'incorrect'}")

        # Check spam prediction
        if feedback.corrected_spam is not None:
            spam_correct = (feedback.corrected_spam == classification.is_spam)
            logger.debug(f"Spam prediction was {'correct' if spam_correct else 'incorrect'}")

        # Check priority prediction
        if feedback.corrected_priority_level and classification.priority_level:
            priority_correct = (feedback.corrected_priority_level == classification.priority_level)
            logger.debug(f"Priority prediction was {'correct' if priority_correct else 'incorrect'}")

    async def get_feedback_history(
        self,
        limit: int = 50,
        offset: int = 0,
        email_id: Optional[str] = None
    ) -> List[Feedback]:
        """
        Get feedback history

        Optionally filter by email_id
        """
        query = select(Feedback).order_by(Feedback.created_at.desc())

        if email_id:
            query = query.where(Feedback.email_id == email_id)

        query = query.limit(limit).offset(offset)

        result = await self.db.execute(query)
        return result.scalars().all()
