"""
Sender Service
Tracks sender reputation and spam rates
"""

import logging
from typing import Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import Sender, Email
from app.core.id_generator import generate_sender_id

logger = logging.getLogger(__name__)


class SenderService:
    """
    Service for managing sender reputation

    Responsibilities:
    - Track sender email counts and spam rates
    - Update reputation scores based on feedback
    - Identify trusted/blocked senders
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_or_create_sender(
        self,
        email_address: str,
        domain: str,
        display_name: Optional[str] = None
    ) -> Sender:
        """Get existing sender or create new one"""
        # Check if sender exists
        result = await self.db.execute(
            select(Sender).where(Sender.email_address == email_address)
        )
        sender = result.scalar_one_or_none()

        if sender:
            # Update last seen
            sender.last_seen = datetime.utcnow()
            logger.debug(f"Found existing sender: {email_address}")
            return sender

        # Create new sender
        sender = Sender(
            id=generate_sender_id(),
            email_address=email_address,
            domain=domain,
            display_name=display_name,
            email_count=0,
            spam_count=0,
            spam_rate=0.0,
            last_category_id=None,
            category_consistency=0.0,
            user_whitelisted=False,
            user_blacklisted=False,
            auto_blocked=False,
            trust_score=0.5,  # Neutral starting trust
            first_seen=datetime.utcnow(),
            last_seen=datetime.utcnow()
        )

        self.db.add(sender)
        logger.info(f"Created new sender: {email_address}")
        return sender

    async def record_email(
        self,
        sender: Sender,
        is_spam: bool,
        category_id: Optional[str]
    ):
        """Record that this sender sent an email"""
        sender.email_count += 1
        sender.last_seen = datetime.utcnow()

        if is_spam:
            sender.spam_count += 1

        # Update spam rate
        sender.spam_rate = sender.spam_count / sender.email_count

        # Update category consistency
        if category_id:
            if sender.last_category_id == category_id:
                # Same category - increase consistency
                sender.category_consistency = min(sender.category_consistency + 0.1, 1.0)
            else:
                # Different category - decrease consistency
                sender.category_consistency = max(sender.category_consistency - 0.1, 0.0)
                sender.last_category_id = category_id

        # Update trust score based on spam rate and consistency
        self._update_trust_score(sender)

        # Check if should auto-block
        if sender.spam_rate >= 0.9 and sender.email_count >= 3:
            sender.auto_blocked = True
            logger.warning(f"Auto-blocked sender: {sender.email_address} (spam_rate={sender.spam_rate:.2f})")

        logger.debug(
            f"Updated sender {sender.email_address}: "
            f"spam_rate={sender.spam_rate:.2f}, "
            f"trust={sender.trust_score:.2f}"
        )

    def _update_trust_score(self, sender: Sender):
        """
        Calculate trust score based on spam rate and consistency

        Trust score formula:
        - Base: 1.0 - spam_rate
        - Bonus: +0.2 for high consistency (>0.7)
        - Penalty: -0.3 for high spam rate (>0.5)
        """
        # Base trust from non-spam rate
        base_trust = 1.0 - sender.spam_rate

        # Consistency bonus (up to +0.2)
        consistency_bonus = 0.0
        if sender.category_consistency > 0.7:
            consistency_bonus = 0.2

        # Spam penalty (up to -0.3)
        spam_penalty = 0.0
        if sender.spam_rate > 0.5:
            spam_penalty = -0.3 * (sender.spam_rate - 0.5) / 0.5

        # Calculate final trust (clamped to 0.0-1.0)
        sender.trust_score = max(0.0, min(1.0, base_trust + consistency_bonus + spam_penalty))

    async def update_from_feedback(
        self,
        sender: Sender,
        was_spam_before: bool,
        is_spam_now: bool,
        category_id: Optional[str]
    ):
        """
        Update sender reputation based on user feedback correction

        This recalculates statistics after a correction
        """
        # If spam classification changed, adjust counts
        if was_spam_before and not is_spam_now:
            # Was incorrectly marked as spam
            sender.spam_count = max(0, sender.spam_count - 1)
            logger.info(f"Reduced spam count for {sender.email_address}")

        elif not was_spam_before and is_spam_now:
            # Was missed as spam
            sender.spam_count += 1
            logger.info(f"Increased spam count for {sender.email_address}")

        # Recalculate spam rate
        if sender.email_count > 0:
            sender.spam_rate = sender.spam_count / sender.email_count

        # Update category
        if category_id:
            sender.last_category_id = category_id

        # Recalculate trust score
        self._update_trust_score(sender)

        # Update auto-block status
        if sender.spam_rate >= 0.9 and sender.email_count >= 3:
            sender.auto_blocked = True
        elif sender.spam_rate < 0.5:
            sender.auto_blocked = False

        logger.debug(
            f"Updated sender from feedback: {sender.email_address}, "
            f"spam_rate={sender.spam_rate:.2f}, trust={sender.trust_score:.2f}"
        )

    async def whitelist_sender(self, sender: Sender):
        """Mark sender as user-whitelisted"""
        sender.user_whitelisted = True
        sender.user_blacklisted = False
        sender.auto_blocked = False
        sender.trust_score = 1.0
        logger.info(f"Whitelisted sender: {sender.email_address}")

    async def blacklist_sender(self, sender: Sender):
        """Mark sender as user-blacklisted"""
        sender.user_blacklisted = True
        sender.user_whitelisted = False
        sender.auto_blocked = True
        sender.trust_score = 0.0
        logger.info(f"Blacklisted sender: {sender.email_address}")

    async def get_sender_reputation(self, email_address: str) -> Optional[dict]:
        """
        Get sender reputation summary

        Returns dict with reputation metrics or None if sender not found
        """
        result = await self.db.execute(
            select(Sender).where(Sender.email_address == email_address)
        )
        sender = result.scalar_one_or_none()

        if not sender:
            return None

        return {
            "email_address": sender.email_address,
            "domain": sender.domain,
            "email_count": sender.email_count,
            "spam_rate": sender.spam_rate,
            "trust_score": sender.trust_score,
            "category_consistency": sender.category_consistency,
            "is_whitelisted": sender.user_whitelisted,
            "is_blacklisted": sender.user_blacklisted,
            "is_auto_blocked": sender.auto_blocked,
            "first_seen": sender.first_seen,
            "last_seen": sender.last_seen
        }
