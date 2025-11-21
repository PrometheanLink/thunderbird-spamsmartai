"""
Pattern Model
Stores learned patterns from user feedback for intelligent classification
"""

from datetime import datetime
from sqlalchemy import Column, String, Text, Float, Integer, Boolean, DateTime, ForeignKey, Index, CheckConstraint
from sqlalchemy.orm import relationship

from app.core.database import Base


class Pattern(Base):
    """
    Pattern model - learned classification patterns

    Extracts and stores patterns from user feedback to improve future classifications
    Patterns gain/lose confidence based on correctness over time
    """

    __tablename__ = "patterns"

    # Primary key
    id = Column(String, primary_key=True)  # pat_xxxxxxxxxxxx

    # Pattern type
    type = Column(String, nullable=False)  # sender_domain | subject_keyword | body_theme | time_pattern | custom_rule

    # Pattern data (JSON representation)
    pattern_data = Column(Text, nullable=False)  # JSON: {"domain": "example.com"} or {"keyword": "invoice"}

    # Associated predictions
    category_id = Column(String, ForeignKey("categories.id", ondelete="CASCADE"))
    spam_indicator = Column(Boolean, default=False)  # Does this pattern indicate spam?
    priority_indicator = Column(String)  # 'high' | 'medium' | 'low' | NULL

    # Learning metrics
    confidence_weight = Column(Float, default=0.5)  # 0.0 to 1.0 (starts at 0.5, adjusts with accuracy)
    match_count = Column(Integer, default=0)  # How many times this pattern matched
    correct_count = Column(Integer, default=0)  # How many times the prediction was correct
    incorrect_count = Column(Integer, default=0)  # How many times it was wrong

    # Usage tracking
    last_matched = Column(DateTime)  # Last time this pattern was used

    # Audit
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    category = relationship("Category")

    # Constraints and Indexes
    __table_args__ = (
        CheckConstraint('confidence_weight >= 0.0 AND confidence_weight <= 1.0', name='check_confidence_range'),
        CheckConstraint(
            "type IN ('sender_domain', 'subject_keyword', 'body_theme', 'time_pattern', 'custom_rule')",
            name='check_pattern_type_values'
        ),
        CheckConstraint(
            "priority_indicator IS NULL OR priority_indicator IN ('high', 'medium', 'low')",
            name='check_priority_indicator_values'
        ),
        Index('idx_patterns_type', 'type'),
        Index('idx_patterns_category_id', 'category_id'),
        Index('idx_patterns_confidence_weight', confidence_weight.desc()),  # DESC for highest confidence first
        Index('idx_patterns_spam_indicator', 'spam_indicator'),
    )

    def __repr__(self):
        return f"<Pattern(id={self.id}, type={self.type}, confidence={self.confidence_weight:.2f}, matches={self.match_count})>"

    @property
    def accuracy(self) -> float:
        """Calculate pattern accuracy percentage"""
        if self.match_count == 0:
            return 0.0
        return (self.correct_count / self.match_count) * 100.0
