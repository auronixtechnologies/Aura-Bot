from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
from jose import jwt
from Utils import dependencies as deps
from Utils.config import settings
from database import user_repository, observability_repository
from schemas.token import TokenPayload
from services.chat_service import ChatService
from schemas.chat import ChatRequest, ChatResponse, ChatMessageResponse, FeedbackRequest

router = APIRouter()

async def get_optional_admin_user(
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(deps.get_db)
) -> Optional[dict]:
    """Helper dependency to optionally authenticate an admin/superuser from header."""
    if not authorization or not authorization.startswith("Bearer "):
        return None
    try:
        token = authorization.split(" ")[1]
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
        user = await user_repository.get_user_by_id(db, int(token_data.sub))
        if user and user.get("is_superuser") and user.get("is_active"):
            return user
    except Exception:
        pass
    return None

@router.post("/", response_model=ChatResponse)
async def chat_with_bot(
    chat_request: ChatRequest,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: Optional[dict] = Depends(get_optional_admin_user)
):
    """
    Public chatbot endpoint. Send session_id (optional) and message.
    Resolves tenant from X-Tenant subdomain header and isolation rules apply.
    Supports debug mode for admin users.
    """
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Tenant header is required to direct chat to a specific college."
        )
    
    # Enforce admin debug check
    debug_mode = chat_request.debug or False
    if debug_mode and not admin_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Debug mode is only accessible to admins."
        )

    result = await ChatService.chat_with_bot(
        db=db,
        tenant_id=tenant["id"],
        user_id=admin_user["id"] if admin_user else None,
        session_id=chat_request.session_id,
        message=chat_request.message,
        debug=debug_mode
    )
    return result

@router.get("/history", response_model=List[ChatMessageResponse])
async def get_chat_history(
    session_id: str,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant)
):
    """
    Retrieve message history for a specific chat session.
    Isolates by checking that the session belongs to the current tenant.
    """
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Tenant header is required."
        )
    return await ChatService.get_history(db, tenant["id"], session_id)

@router.post("/feedback")
async def submit_feedback(
    feedback_request: FeedbackRequest,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant)
):
    """
    Public feedback endpoint. Users submit helpful/not_helpful ratings for a bot answer.
    """
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Tenant header is required."
        )
    
    from models.chat_message import ChatMessage
    from models.chat_session import ChatSession
    from sqlalchemy import select

    # Retrieve bot message
    result = await db.execute(select(ChatMessage).where(ChatMessage.id == feedback_request.chat_id))
    bot_msg = result.scalar_one_or_none()

    if not bot_msg or bot_msg.role != "model":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat message not found."
        )

    # Verify session belongs to tenant (isolation)
    session_result = await db.execute(select(ChatSession).where(ChatSession.id == bot_msg.session_id))
    session_obj = session_result.scalar_one_or_none()

    if not session_obj or session_obj.tenant_id != tenant["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Unauthorized access to message feedback."
        )

    # Find the corresponding user question (last message in that session before this bot response)
    user_msg_result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == bot_msg.session_id)
        .where(ChatMessage.role == "user")
        .where(ChatMessage.id < bot_msg.id)
        .order_by(ChatMessage.id.desc())
        .limit(1)
    )
    user_msg = user_msg_result.scalar_one_or_none()
    user_question = user_msg.message if user_msg else "Unknown"

    feedback_entry = await observability_repository.log_feedback(
        session=db,
        chat_id=bot_msg.id,
        tenant_id=tenant["id"],
        user_question=user_question,
        answer=bot_msg.message,
        rating=feedback_request.rating
    )

    return {"status": "success", "feedback_id": feedback_entry.id}

@router.get("/analytics/top-questions")
async def get_top_questions(
    limit: int = 10,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_superuser)
):
    """Get the most frequently asked questions for the tenant."""
    if not tenant:
         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    return await observability_repository.get_top_questions(db, tenant["id"], limit)

@router.get("/analytics/failed-queries")
async def get_failed_queries(
    limit: int = 50,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_superuser)
):
    """Get log of queries that failed (unanswered or blocked)."""
    if not tenant:
         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    return await observability_repository.get_failed_queries(db, tenant["id"], limit)

@router.get("/analytics/intent-distribution")
async def get_intent_distribution(
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_superuser)
):
    """Get distribution of categorized intents."""
    if not tenant:
         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    return await observability_repository.get_intent_distribution(db, tenant["id"])

@router.get("/analytics/feedback-summary")
async def get_feedback_summary(
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_superuser)
):
    """Get feedback rating aggregates and helpfulness ratio."""
    if not tenant:
         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    return await observability_repository.get_feedback_summary(db, tenant["id"])

@router.get("/analytics/retrieval-performance")
async def get_retrieval_performance(
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_superuser)
):
    """Get latency analytics and low confidence metrics."""
    if not tenant:
         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    return await observability_repository.get_retrieval_performance(db, tenant["id"])

@router.get("/analytics/knowledge-gaps")
async def get_knowledge_gaps(
    limit: int = 10,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_superuser)
):
    """Identify knowledge gaps (low confidence or unanswered questions)."""
    if not tenant:
         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    return await observability_repository.get_knowledge_gaps(db, tenant["id"], limit)
