"""
Email Model
Stores email metadata and content
"""

from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, LargeBinary, Index
from sqlalchemy.orm import relationship

from app.core.database import Base


class Email(Base):
    """Email model - stores email metadata and content"""

    __tablename__ = "emails"

    # Primary key
    id = Column(String, primary_key=True)  # eml_xxxxxxxxxxxx

    # Client identification
    client_email_id = Column(String, nullable=False)
    account_id = Column(String, nullable=False)
    folder = Column(String, nullable=False)

    # Email addresses
    from_address = Column(String, nullable=False)
    from_domain = Column(String, nullable=False, index=True)
    from_display_name = Column(String)
    to_addresses = Column(Text)  # JSON array
    cc_addresses = Column(Text)  # JSON array
    bcc_addresses = Column(Text)  # JSON array

    # Content
    subject = Column(Text)
    body_plain = Column(Text)
    body_html = Column(Text)

    # Metadata
    timestamp = Column(DateTime, nullable=False)
    thread_id = Column(String, index=True)
    headers = Column(Text)  # JSON object

    # ML data
    embedding = Column(LargeBinary)  # Vector embedding
    embedding_model = Column(String)

    # Audit
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    classifications = relationship("Classification", back_populates="email", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index('idx_emails_client_unique', 'client_email_id', 'account_id', unique=True),
        Index('idx_emails_folder', 'folder'),
        Index('idx_emails_account_id', 'account_id'),
        Index('ix_emails_timestamp', timestamp.desc()),  # DESC for sorting recent emails first
    )

    def __repr__(self):
        return f"<Email(id={self.id}, from={self.from_address}, subject={self.subject[:50] if self.subject else 'No subject'})>"
