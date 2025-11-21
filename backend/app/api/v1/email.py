"""
Email API Endpoints
Handles email analysis and related operations
"""

import time
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import __api_version__
from app.core.database import get_db
from app.core.id_generator import generate_email_id, generate_analysis_id, generate_classification_id
from app.core.constants import PriorityLevel
from app.schemas.email import (
    EmailAnalyzeRequest,
    EmailAnalyzeResponse,
    AnalysisResults,
    CategoryResult,
    SpamResult,
    PriorityResult,
    AnalysisFlags,
    AnalysisDiagnostics,
)
from app.models import Email, Classification
from datetime import datetime
import json

router = APIRouter()


@router.post("/email/analyze", response_model=EmailAnalyzeResponse)
async def analyze_email(
    request: EmailAnalyzeRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Analyze an email and return classification results.

    Phase 1: Returns hardcoded stub response
    Phase 2: Will integrate with Ollama and ML models
    """
    start_time = time.time()

    # Extract email data
    email_data = request.email

    # Generate IDs
    email_id = generate_email_id()
    analysis_id = generate_analysis_id()
    classification_id = generate_classification_id()

    # Extract domain from sender
    from_domain = email_data.from_.split("@")[1] if "@" in email_data.from_ else "unknown"

    # Create email record
    email = Email(
        id=email_id,
        client_email_id=email_data.client_email_id,
        account_id=email_data.account_id,
        folder=email_data.folder,
        from_address=email_data.from_,
        from_domain=from_domain,
        from_display_name=None,  # TODO: Extract from headers
        to_addresses=json.dumps(email_data.to),
        cc_addresses=json.dumps(email_data.cc) if email_data.cc else None,
        bcc_addresses=json.dumps(email_data.bcc) if email_data.bcc else None,
        subject=email_data.subject,
        body_plain=email_data.body_plain,
        body_html=email_data.body_html,
        timestamp=email_data.timestamp,
        thread_id=email_data.thread_id_hint,
        headers=json.dumps(email_data.headers) if email_data.headers else None,
        embedding=None,  # Phase 2: Generate embedding
        embedding_model=None,
    )

    db.add(email)

    # Phase 1: Hardcoded stub classification
    # Phase 2: Will use ML models

    # Simple rule-based classification for Phase 1
    is_spam = _stub_spam_detection(email_data)
    priority_level, priority_score = _stub_priority_scoring(email_data)
    category_id, category_name, category_confidence = _stub_categorization(email_data)

    # Create classification record
    classification = Classification(
        id=classification_id,
        email_id=email_id,
        analysis_id=analysis_id,
        category_id=category_id,
        category_confidence=category_confidence,
        spam_score=0.95 if is_spam else 0.15,
        is_spam=is_spam,
        spam_reason="Suspicious keywords detected" if is_spam else "Sender appears legitimate",
        spam_auto_blocked=False,
        priority_level=priority_level,
        priority_score=priority_score,
        priority_factors=json.dumps(["stub_analysis"]),
        actions=json.dumps([]),  # Phase 3: Extract actions
        auto_reply_suggestion=None,  # Phase 3: Generate replies
        model_used="stub_classifier_v1",  # Phase 2: Will be ollama model name
        embedding_model=None,
        used_fallback_rules=True,  # Phase 1: Always using rules
        partial_results=False,
        processing_ms=int((time.time() - start_time) * 1000),
    )

    db.add(classification)
    await db.commit()

    # Build response
    results = AnalysisResults(
        category=CategoryResult(
            id=category_id,
            name=category_name,
            confidence=category_confidence,
            parent_category=None
        ) if request.requested_outputs.categorization else None,
        spam=SpamResult(
            is_spam=is_spam,
            score=0.95 if is_spam else 0.15,
            reason="Suspicious keywords detected" if is_spam else "Sender appears legitimate",
            auto_blocked=False
        ) if request.requested_outputs.spam_score else None,
        priority=PriorityResult(
            level=priority_level,
            score=priority_score,
            factors=["stub_analysis"]
        ) if request.requested_outputs.priority else None,
        actions=[],  # Phase 3
        auto_reply=None  # Phase 3
    )

    flags = AnalysisFlags(
        used_fallback_rules=True,  # Phase 1: Always true
        partial_results=False,
        degraded_mode=False
    )

    diagnostics = AnalysisDiagnostics(
        processing_ms=classification.processing_ms,
        model_used="stub_classifier_v1",
        embedding_model=None,
        pattern_matches=0,
        similar_emails_found=0
    )

    return EmailAnalyzeResponse(
        analysis_id=analysis_id,
        email_id=email_id,
        version=__api_version__,
        results=results,
        flags=flags,
        diagnostics=diagnostics
    )


# =============================================================================
# Stub Classification Functions (Phase 1 Only)
# =============================================================================

def _stub_spam_detection(email_data) -> bool:
    """Simple rule-based spam detection for Phase 1"""
    spam_keywords = ["viagra", "casino", "lottery", "winner", "claim prize", "nigerian prince"]

    subject_lower = (email_data.subject or "").lower()
    body_lower = (email_data.body_plain or "").lower()

    for keyword in spam_keywords:
        if keyword in subject_lower or keyword in body_lower:
            return True

    return False


def _stub_priority_scoring(email_data) -> tuple[str, float]:
    """Simple rule-based priority scoring for Phase 1"""
    subject_lower = (email_data.subject or "").lower()

    # High priority keywords
    if any(kw in subject_lower for kw in ["urgent", "important", "asap", "deadline"]):
        return (PriorityLevel.HIGH, 0.85)

    # Low priority keywords
    if any(kw in subject_lower for kw in ["newsletter", "unsubscribe", "promotional"]):
        return (PriorityLevel.LOW, 0.25)

    # Default: medium priority
    return (PriorityLevel.MEDIUM, 0.5)


def _stub_categorization(email_data) -> tuple[str, str, float]:
    """Simple rule-based categorization for Phase 1"""
    subject_lower = (email_data.subject or "").lower()
    body_lower = (email_data.body_plain or "").lower()

    # Finance keywords
    if any(kw in subject_lower or kw in body_lower for kw in ["invoice", "payment", "bill", "receipt", "transaction"]):
        return ("cat_finance", "Finance / Billing", 0.75)

    # Newsletter keywords
    if any(kw in subject_lower for kw in ["newsletter", "digest", "weekly", "monthly"]):
        return ("cat_newsletters", "Newsletters", 0.70)

    # Work keywords
    if any(kw in subject_lower or kw in body_lower for kw in ["meeting", "project", "deadline", "report"]):
        return ("cat_work", "Work", 0.65)

    # Default: Personal
    return ("cat_personal", "Personal", 0.40)
