"""
Category Model
Stores email categories (user-defined and system)
"""

from datetime import datetime
from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.core.database import Base


class Category(Base):
    """Category model - user-defined and system categories"""

    __tablename__ = "categories"

    # Primary key
    id = Column(String, primary_key=True)  # cat_slug

    # Category info
    name = Column(String, nullable=False, unique=True)
    description = Column(Text)

    # Hierarchy
    parent_id = Column(String, ForeignKey("categories.id", ondelete="SET NULL"), index=True)

    # UI
    color = Column(String, default="#808080")  # Hex color
    icon = Column(String)  # Icon name or emoji

    # Auto-application
    auto_apply_rule = Column(Text)  # JSON rule definition

    # Stats
    email_count = Column(Integer, default=0)

    # Audit
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    parent = relationship("Category", remote_side=[id], backref="children")
    classifications = relationship("Classification", back_populates="category")

    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name})>"
