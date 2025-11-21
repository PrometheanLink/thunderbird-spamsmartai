"""
Feedback API Endpoints
Handles user feedback submission and learning
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.feedback import (
    FeedbackSubmitRequest,
    FeedbackSubmitResponse,
    FeedbackHistoryResponse,
    FeedbackHistoryItem,
    LearningMetrics,
    ExtractedPattern
)
from app.services.feedback_service import FeedbackService

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/feedback", response_model=FeedbackSubmitResponse, status_code=status.HTTP_201_CREATED)
async def submit_feedback(
    request: FeedbackSubmitRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Submit user feedback on an email analysis

    This endpoint:
    - Stores the user's corrections
    - Extracts new patterns from the feedback
    - Reinforces existing patterns
    - Updates sender reputation
    - Returns what was learned
    """
    try:
        feedback_service = FeedbackService(db)

        result = await feedback_service.submit_feedback(
            email_id=request.email_id,
            analysis_id=request.analysis_id,
            corrections=request.corrections.dict(exclude_unset=True),
            notes=request.notes,
            user_id=request.user_id
        )

        return FeedbackSubmitResponse(
            feedback_id=result["feedback_id"],
            status=result["status"],
            message=result["message"],
            learning_metrics=LearningMetrics(**result["learning_metrics"]),
            extracted_patterns=[
                ExtractedPattern(**p) for p in result["extracted_patterns"]
            ],
            processing_ms=result["processing_ms"]
        )

    except ValueError as e:
        logger.error(f"Feedback submission validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Feedback submission failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process feedback"
        )


@router.get("/feedback/history", response_model=FeedbackHistoryResponse)
async def get_feedback_history(
    limit: int = 50,
    offset: int = 0,
    email_id: str = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Get feedback history

    Optionally filter by email_id to see all feedback for a specific email
    """
    try:
        feedback_service = FeedbackService(db)

        feedbacks = await feedback_service.get_feedback_history(
            limit=limit,
            offset=offset,
            email_id=email_id
        )

        items = []
        for feedback in feedbacks:
            items.append(FeedbackHistoryItem(
                feedback_id=feedback.id,
                email_id=feedback.email_id,
                analysis_id=feedback.analysis_id,
                created_at=feedback.created_at,
                corrected_category=feedback.corrected_category.name if feedback.corrected_category else None,
                corrected_spam=feedback.corrected_spam,
                corrected_priority=feedback.corrected_priority_level,
                has_notes=bool(feedback.notes)
            ))

        return FeedbackHistoryResponse(
            total=len(items),
            items=items,
            page=1 + (offset // limit),
            page_size=limit
        )

    except Exception as e:
        logger.error(f"Failed to fetch feedback history: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch feedback history"
        )
