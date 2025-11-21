"""
Email Schemas
API request/response schemas for email endpoints
Based on contracts in planning/SYSTEM-CONSTANTS.md
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# =============================================================================
# Request Schemas
# =============================================================================

class EmailData(BaseModel):
    """Email data from Thunderbird extension"""
    client_email_id: str = Field(..., description="Thunderbird's message key")
    account_id: str = Field(..., description="Thunderbird account identifier")
    folder: str = Field(..., description="Mail folder (INBOX, Sent, etc.)")
    from_: str = Field(..., alias="from", description="Sender email address")
    to: list[str] = Field(..., description="Recipient email addresses")
    cc: Optional[list[str]] = Field(default_factory=list, description="CC addresses")
    bcc: Optional[list[str]] = Field(default_factory=list, description="BCC addresses")
    subject: Optional[str] = Field(None, description="Email subject")
    body_plain: Optional[str] = Field(None, description="Plain text body")
    body_html: Optional[str] = Field(None, description="HTML body")
    timestamp: datetime = Field(..., description="Email timestamp (ISO 8601)")
    headers: Optional[dict] = Field(default_factory=dict, description="Email headers")
    thread_id_hint: Optional[str] = Field(None, description="Thread identifier hint")

    class Config:
        populate_by_name = True  # Allow both 'from' and 'from_'


class RequestedOutputs(BaseModel):
    """Which analysis outputs are requested"""
    categorization: bool = True
    spam_score: bool = True
    priority: bool = True
    actions: bool = False  # Phase 3
    auto_reply_suggestion: bool = False  # Phase 3


class EmailAnalyzeRequest(BaseModel):
    """Request to analyze an email"""
    client_version: str = Field(..., description="Extension version")
    email: EmailData
    requested_outputs: Optional[RequestedOutputs] = Field(default_factory=RequestedOutputs)


# =============================================================================
# Response Schemas
# =============================================================================

class CategoryResult(BaseModel):
    """Category classification result"""
    id: str = Field(..., description="Category ID (cat_xxx)")
    name: str = Field(..., description="Category name")
    confidence: float = Field(..., description="Confidence score (0.0-1.0)")
    parent_category: Optional[str] = Field(None, description="Parent category ID")


class SpamResult(BaseModel):
    """Spam detection result"""
    is_spam: bool = Field(..., description="Is this spam?")
    score: float = Field(..., description="Spam score (0.0-1.0)")
    reason: str = Field(..., description="Human-readable reason")
    auto_blocked: bool = Field(default=False, description="Was it auto-blocked?")


class PriorityResult(BaseModel):
    """Priority scoring result"""
    level: str = Field(..., description="Priority level: high | medium | low")
    score: float = Field(..., description="Priority score (0.0-1.0)")
    factors: list[str] = Field(..., description="Factors that influenced the score")


class ActionItem(BaseModel):
    """Extracted action item"""
    type: str = Field(..., description="Action type: task | meeting | follow_up | deadline | reminder")
    description: str = Field(..., description="Action description")
    due: Optional[datetime] = Field(None, description="Due date (ISO 8601)")
    confidence: float = Field(..., description="Confidence (0.0-1.0)")


class AutoReply(BaseModel):
    """Auto-reply suggestion"""
    suggested: bool = Field(..., description="Is a reply suggested?")
    subject: str = Field(..., description="Suggested subject")
    body: str = Field(..., description="Suggested body")
    confidence: float = Field(..., description="Confidence (0.0-1.0)")


class AnalysisResults(BaseModel):
    """Analysis results"""
    category: Optional[CategoryResult] = None
    spam: Optional[SpamResult] = None
    priority: Optional[PriorityResult] = None
    actions: Optional[list[ActionItem]] = Field(default_factory=list)
    auto_reply: Optional[AutoReply] = None


class AnalysisFlags(BaseModel):
    """Analysis flags"""
    used_fallback_rules: bool = Field(default=False, description="Used rule-based fallback?")
    partial_results: bool = Field(default=False, description="Some results missing?")
    degraded_mode: bool = Field(default=False, description="Running in degraded mode?")


class AnalysisDiagnostics(BaseModel):
    """Analysis diagnostics"""
    processing_ms: int = Field(..., description="Processing time in milliseconds")
    model_used: Optional[str] = Field(None, description="AI model used")
    embedding_model: Optional[str] = Field(None, description="Embedding model used")
    pattern_matches: int = Field(default=0, description="Number of pattern matches")
    similar_emails_found: int = Field(default=0, description="Similar emails found")


class EmailAnalyzeResponse(BaseModel):
    """Response from email analysis"""
    analysis_id: str = Field(..., description="Analysis ID (anl_xxx)")
    email_id: str = Field(..., description="Email ID (eml_xxx)")
    version: str = Field(..., description="API version")
    results: AnalysisResults
    flags: AnalysisFlags
    diagnostics: AnalysisDiagnostics
