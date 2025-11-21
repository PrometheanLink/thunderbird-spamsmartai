"""
Feedback Schemas
API request/response schemas for user feedback endpoints
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# =============================================================================
# Request Schemas
# =============================================================================

class FeedbackCorrections(BaseModel):
    """Corrections provided by user"""
    category_id: Optional[str] = Field(None, description="Corrected category ID (cat_xxx)")
    is_spam: Optional[bool] = Field(None, description="Corrected spam classification")
    priority_level: Optional[str] = Field(None, description="Corrected priority: high | medium | low")
    actions: Optional[list[dict]] = Field(None, description="Adjusted action items")
    auto_reply_used: Optional[bool] = Field(None, description="Did user use the suggested auto-reply?")


class FeedbackSubmitRequest(BaseModel):
    """Request to submit user feedback on an email analysis"""
    email_id: str = Field(..., description="Email ID (eml_xxx)")
    analysis_id: str = Field(..., description="Analysis ID (anl_xxx)")
    corrections: FeedbackCorrections = Field(..., description="User corrections")
    notes: Optional[str] = Field(None, description="Optional user notes")
    user_id: Optional[str] = Field(None, description="User ID (future: multi-user support)")


# =============================================================================
# Response Schemas
# =============================================================================

class ExtractedPattern(BaseModel):
    """A pattern extracted from feedback"""
    type: str = Field(..., description="Pattern type: sender_domain | subject_keyword | body_theme | etc")
    data: dict = Field(..., description="Pattern data (varies by type)")
    confidence: float = Field(..., description="Initial confidence weight (0.0-1.0)")


class LearningMetrics(BaseModel):
    """Metrics about what was learned from this feedback"""
    patterns_extracted: int = Field(..., description="Number of new patterns extracted")
    patterns_reinforced: int = Field(..., description="Number of existing patterns reinforced")
    patterns_weakened: int = Field(..., description="Number of patterns weakened")
    sender_reputation_updated: bool = Field(..., description="Was sender reputation updated?")


class FeedbackSubmitResponse(BaseModel):
    """Response after submitting feedback"""
    feedback_id: str = Field(..., description="Feedback ID (fbk_xxx)")
    status: str = Field(..., description="Status: success | partial | failed")
    message: str = Field(..., description="Human-readable message")
    learning_metrics: LearningMetrics = Field(..., description="What was learned")
    extracted_patterns: list[ExtractedPattern] = Field(default_factory=list, description="Patterns extracted")
    processing_ms: int = Field(..., description="Processing time in milliseconds")


class FeedbackHistoryItem(BaseModel):
    """Historical feedback item"""
    feedback_id: str = Field(..., description="Feedback ID (fbk_xxx)")
    email_id: str = Field(..., description="Email ID (eml_xxx)")
    analysis_id: str = Field(..., description="Analysis ID (anl_xxx)")
    created_at: datetime = Field(..., description="When feedback was submitted")
    corrected_category: Optional[str] = Field(None, description="Corrected category name")
    corrected_spam: Optional[bool] = Field(None, description="Corrected spam status")
    corrected_priority: Optional[str] = Field(None, description="Corrected priority level")
    has_notes: bool = Field(..., description="Does this feedback have notes?")


class FeedbackHistoryResponse(BaseModel):
    """Response for feedback history query"""
    total: int = Field(..., description="Total feedback items")
    items: list[FeedbackHistoryItem] = Field(..., description="Feedback items")
    page: int = Field(default=1, description="Current page")
    page_size: int = Field(default=50, description="Items per page")
