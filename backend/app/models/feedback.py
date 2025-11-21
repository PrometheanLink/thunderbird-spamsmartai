"""
Feedback Model
Stores user corrections for learning and pattern extraction
"""

from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship

from app.core.database import Base


class Feedback(Base):
    """
    Feedback model - user corrections and learning data

    Stores when users correct AI classifications to improve future accuracy
    """

    __tablename__ = "feedback"

    # Primary key
    id = Column(String, primary_key=True)  # fbk_xxxxxxxxxxxx

    # References
    email_id = Column(String, ForeignKey("emails.id", ondelete="CASCADE"), nullable=False)
    analysis_id = Column(String, nullable=False)  # anl_xxxxxxxxxxxx from classification
    user_id = Column(String)  # usr_xxxxxxxxxxxx (future: multi-user support)

    # Corrections
    corrected_category_id = Column(String, ForeignKey("categories.id", ondelete="SET NULL"))
    corrected_spam = Column(Boolean)  # True if user marked as spam, False if not spam
    corrected_priority_level = Column(String)  # 'high' | 'medium' | 'low'
    actions_adjusted = Column(Text)  # JSON array of action adjustments
    auto_reply_used = Column(Boolean)  # Did user use the suggested auto-reply?

    # User notes
    notes = Column(Text)  # Free-form user notes about this correction

    # Audit
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    email = relationship("Email")
    corrected_category = relationship("Category")

    # Constraints
    __table_args__ = (
        CheckConstraint(
            "corrected_priority_level IS NULL OR corrected_priority_level IN ('high', 'medium', 'low')",
            name='check_corrected_priority_level_values'
        ),
    )

    def __repr__(self):
        return f"<Feedback(id={self.id}, email_id={self.email_id}, category={self.corrected_category_id})>"
