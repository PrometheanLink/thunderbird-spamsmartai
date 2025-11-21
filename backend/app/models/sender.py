"""
Sender Model
Stores sender reputation and history
"""

from datetime import datetime
from sqlalchemy import Column, String, Text, Integer, Float, Boolean, DateTime, Index, CheckConstraint

from app.core.database import Base


class Sender(Base):
    """Sender model - sender reputation and history"""

    __tablename__ = "senders"

    # Primary key
    id = Column(String, primary_key=True)  # snd_xxxxxxxxxxxx

    # Sender identification
    email_address = Column(String, nullable=False, unique=True, index=True)
    domain = Column(String, nullable=False, index=True)
    display_name = Column(String)

    # History
    first_seen = Column(DateTime, nullable=False)
    last_seen = Column(DateTime, nullable=False)
    email_count = Column(Integer, default=0)

    # Spam metrics
    spam_count = Column(Integer, default=0)
    spam_rate = Column(Float, default=0.0)

    # Priority metrics
    avg_priority_score = Column(Float, default=0.5)
    high_priority_count = Column(Integer, default=0)

    # Trust status
    is_trusted = Column(Boolean, default=False, index=True)
    is_blocked = Column(Boolean, default=False, index=True)
    whitelist_reason = Column(Text)
    blacklist_reason = Column(Text)

    # User notes
    notes = Column(Text)

    # Audit
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Constraints and Indexes
    __table_args__ = (
        CheckConstraint('spam_rate >= 0.0 AND spam_rate <= 1.0', name='check_spam_rate_range'),
        CheckConstraint('avg_priority_score >= 0.0 AND avg_priority_score <= 1.0', name='check_avg_priority_range'),
        Index('ix_senders_spam_rate', spam_rate.desc()),  # DESC for finding highest spam senders first
        Index('ix_senders_last_seen', last_seen.desc()),  # DESC for finding most recent senders first
    )

    def __repr__(self):
        return f"<Sender(id={self.id}, email={self.email_address}, spam_rate={self.spam_rate:.2f})>"
