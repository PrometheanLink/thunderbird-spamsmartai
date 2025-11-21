"""
Classification Model
Stores AI analysis results for emails
"""

from datetime import datetime
from sqlalchemy import Column, String, Text, Float, Boolean, Integer, DateTime, ForeignKey, Index, CheckConstraint
from sqlalchemy.orm import relationship

from app.core.database import Base


class Classification(Base):
    """Classification model - AI analysis results"""

    __tablename__ = "classifications"

    # Primary key
    id = Column(String, primary_key=True)  # cls_xxxxxxxxxxxx

    # References
    email_id = Column(String, ForeignKey("emails.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_id = Column(String, nullable=False, unique=True)  # anl_xxxxxxxxxxxx (exposed to extension)

    # Category classification
    category_id = Column(String, ForeignKey("categories.id", ondelete="SET NULL"), index=True)
    category_confidence = Column(Float)

    # Spam detection
    spam_score = Column(Float, nullable=False)
    is_spam = Column(Boolean, nullable=False, index=True)
    spam_reason = Column(Text)
    spam_auto_blocked = Column(Boolean, default=False)

    # Priority scoring
    priority_level = Column(String, nullable=False, index=True)  # 'high' | 'medium' | 'low'
    priority_score = Column(Float, nullable=False)
    priority_factors = Column(Text)  # JSON array

    # Actions & suggestions
    actions = Column(Text)  # JSON array of action objects
    auto_reply_suggestion = Column(Text)  # JSON object or NULL

    # Model info
    model_used = Column(String)
    embedding_model = Column(String)
    used_fallback_rules = Column(Boolean, default=False)
    partial_results = Column(Boolean, default=False)

    # Performance
    processing_ms = Column(Integer)

    # Audit
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    email = relationship("Email", back_populates="classifications")
    category = relationship("Category", back_populates="classifications")

    # Constraints and Indexes
    __table_args__ = (
        CheckConstraint('spam_score >= 0.0 AND spam_score <= 1.0', name='check_spam_score_range'),
        CheckConstraint('priority_score >= 0.0 AND priority_score <= 1.0', name='check_priority_score_range'),
        CheckConstraint(
            'category_confidence IS NULL OR (category_confidence >= 0.0 AND category_confidence <= 1.0)',
            name='check_category_confidence_range'
        ),
        CheckConstraint(
            "priority_level IN ('high', 'medium', 'low')",
            name='check_priority_level_values'
        ),
        Index('ix_classifications_created_at', created_at.desc()),  # DESC for sorting recent classifications first
    )

    def __repr__(self):
        return f"<Classification(id={self.id}, email_id={self.email_id}, category={self.category_id}, spam={self.is_spam})>"
