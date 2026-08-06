"""Visitor repository - database queries for Visitor lifecycle management."""

import json
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, Optional


async def create_visitor(
    session: AsyncSession,
    visitor_id: str,
    tenant_id: int,
    status: str = "ANONYMOUS",
    preferred_language: Optional[str] = None,
    device_hash: Optional[str] = None
) -> Dict[str, Any]:
    query = """
        INSERT INTO visitors (id, tenant_id, status, preferred_language, device_hash, created_at, last_seen_at)
        VALUES (:id, :tenant_id, :status, :preferred_language, :device_hash, NOW(), NOW())
        RETURNING *
    """
    params = {
        "id": visitor_id,
        "tenant_id": tenant_id,
        "status": status,
        "preferred_language": preferred_language,
        "device_hash": device_hash
    }
    result = await session.execute(text(query), params)
    await session.commit()
    return dict(result.mappings().first())

async def get_visitor(session: AsyncSession, visitor_id: str, tenant_id: int) -> Optional[Dict[str, Any]]:
    query = "SELECT * FROM visitors WHERE id = :id AND tenant_id = :tenant_id"
    result = await session.execute(text(query), {"id": visitor_id, "tenant_id": tenant_id})
    row = result.mappings().first()
    return dict(row) if row else None

async def update_visitor_status(session: AsyncSession, visitor_id: str, status: str) -> None:
    query = "UPDATE visitors SET status = :status, last_seen_at = NOW() WHERE id = :id"
    await session.execute(text(query), {"status": status, "id": visitor_id})
    await session.commit()

async def link_visitor_to_lead(session: AsyncSession, visitor_id: str, lead_id: int, status: str = "LEAD") -> None:
    query = "UPDATE visitors SET lead_id = :lead_id, status = :status, last_seen_at = NOW() WHERE id = :id"
    await session.execute(text(query), {"lead_id": lead_id, "status": status, "id": visitor_id})
    await session.commit()

async def update_visitor_last_seen(session: AsyncSession, visitor_id: str) -> None:
    query = "UPDATE visitors SET last_seen_at = NOW() WHERE id = :id"
    await session.execute(text(query), {"id": visitor_id})
    await session.commit()

async def get_visitor_profile(session: AsyncSession, visitor_id: str, tenant_id: int) -> Optional[Dict[str, Any]]:
    query = "SELECT * FROM visitor_profiles WHERE visitor_id = :visitor_id AND tenant_id = :tenant_id"
    result = await session.execute(text(query), {"visitor_id": visitor_id, "tenant_id": tenant_id})
    row = result.mappings().first()
    return dict(row) if row else None

async def upsert_visitor_profile(
    session: AsyncSession,
    visitor_id: str,
    tenant_id: int,
    profile_data: Dict[str, Any]
) -> Dict[str, Any]:
    # Check existing profile
    existing = await get_visitor_profile(session, visitor_id, tenant_id)
    if not existing:
        query = """
            INSERT INTO visitor_profiles (
                visitor_id, tenant_id, interested_course, alternative_courses, preferred_department,
                marks, preferred_degree, budget, scholarship_interest, financial_aid_interest,
                hostel_required, transportation_required, preferred_language, home_city, state, country,
                frequently_asked_topics, conversation_style, returning_visitor_count, total_conversations,
                engagement_score, admission_stage, wants_counselor, followup_requested, preferred_contact_time,
                memory_facts, memory_confidence, fact_history, created_at, updated_at
            ) VALUES (
                :visitor_id, :tenant_id, :interested_course, :alternative_courses, :preferred_department,
                :marks, :preferred_degree, :budget, :scholarship_interest, :financial_aid_interest,
                :hostel_required, :transportation_required, :preferred_language, :home_city, :state, :country,
                :frequently_asked_topics, :conversation_style, :returning_visitor_count, :total_conversations,
                :engagement_score, :admission_stage, :wants_counselor, :followup_requested, :preferred_contact_time,
                :memory_facts, :memory_confidence, :fact_history, NOW(), NOW()
            )
            RETURNING *
        """
        params = {
            "visitor_id": visitor_id,
            "tenant_id": tenant_id,
            "interested_course": profile_data.get("interested_course"),
            "alternative_courses": json.dumps(profile_data.get("alternative_courses", [])),
            "preferred_department": profile_data.get("preferred_department"),
            "marks": profile_data.get("marks"),
            "preferred_degree": profile_data.get("preferred_degree"),
            "budget": profile_data.get("budget"),
            "scholarship_interest": profile_data.get("scholarship_interest", False),
            "financial_aid_interest": profile_data.get("financial_aid_interest", False),
            "hostel_required": profile_data.get("hostel_required", False),
            "transportation_required": profile_data.get("transportation_required", False),
            "preferred_language": profile_data.get("preferred_language"),
            "home_city": profile_data.get("home_city"),
            "state": profile_data.get("state"),
            "country": profile_data.get("country"),
            "frequently_asked_topics": json.dumps(profile_data.get("frequently_asked_topics", [])),
            "conversation_style": profile_data.get("conversation_style", "STANDARD"),
            "returning_visitor_count": profile_data.get("returning_visitor_count", 1),
            "total_conversations": profile_data.get("total_conversations", 1),
            "engagement_score": profile_data.get("engagement_score", 0),
            "admission_stage": profile_data.get("admission_stage", "JUST_EXPLORING"),
            "wants_counselor": profile_data.get("wants_counselor", False),
            "followup_requested": profile_data.get("followup_requested", False),
            "preferred_contact_time": profile_data.get("preferred_contact_time"),
            "memory_facts": json.dumps(profile_data.get("memory_facts", {})),
            "memory_confidence": json.dumps(profile_data.get("memory_confidence", {})),
            "fact_history": json.dumps(profile_data.get("fact_history", []))
        }
        result = await session.execute(text(query), params)
        await session.commit()
        return dict(result.mappings().first())
    else:
        query = """
            UPDATE visitor_profiles SET
                interested_course = COALESCE(:interested_course, interested_course),
                alternative_courses = :alternative_courses,
                preferred_department = COALESCE(:preferred_department, preferred_department),
                marks = COALESCE(:marks, marks),
                preferred_degree = COALESCE(:preferred_degree, preferred_degree),
                budget = COALESCE(:budget, budget),
                scholarship_interest = COALESCE(:scholarship_interest, scholarship_interest),
                financial_aid_interest = COALESCE(:financial_aid_interest, financial_aid_interest),
                hostel_required = COALESCE(:hostel_required, hostel_required),
                transportation_required = COALESCE(:transportation_required, transportation_required),
                preferred_language = COALESCE(:preferred_language, preferred_language),
                home_city = COALESCE(:home_city, home_city),
                state = COALESCE(:state, state),
                country = COALESCE(:country, country),
                frequently_asked_topics = :frequently_asked_topics,
                conversation_style = COALESCE(:conversation_style, conversation_style),
                returning_visitor_count = COALESCE(:returning_visitor_count, returning_visitor_count),
                total_conversations = COALESCE(:total_conversations, total_conversations),
                engagement_score = COALESCE(:engagement_score, engagement_score),
                admission_stage = COALESCE(:admission_stage, admission_stage),
                wants_counselor = COALESCE(:wants_counselor, wants_counselor),
                followup_requested = COALESCE(:followup_requested, followup_requested),
                preferred_contact_time = COALESCE(:preferred_contact_time, preferred_contact_time),
                memory_facts = :memory_facts,
                memory_confidence = :memory_confidence,
                fact_history = :fact_history,
                updated_at = NOW()
            WHERE visitor_id = :visitor_id AND tenant_id = :tenant_id
            RETURNING *
        """
        params = {
            "visitor_id": visitor_id,
            "tenant_id": tenant_id,
            "interested_course": profile_data.get("interested_course"),
            "alternative_courses": json.dumps(profile_data.get("alternative_courses", existing.get("alternative_courses", []))),
            "preferred_department": profile_data.get("preferred_department"),
            "marks": profile_data.get("marks"),
            "preferred_degree": profile_data.get("preferred_degree"),
            "budget": profile_data.get("budget"),
            "scholarship_interest": profile_data.get("scholarship_interest"),
            "financial_aid_interest": profile_data.get("financial_aid_interest"),
            "hostel_required": profile_data.get("hostel_required"),
            "transportation_required": profile_data.get("transportation_required"),
            "preferred_language": profile_data.get("preferred_language"),
            "home_city": profile_data.get("home_city"),
            "state": profile_data.get("state"),
            "country": profile_data.get("country"),
            "frequently_asked_topics": json.dumps(profile_data.get("frequently_asked_topics", existing.get("frequently_asked_topics", []))),
            "conversation_style": profile_data.get("conversation_style"),
            "returning_visitor_count": profile_data.get("returning_visitor_count"),
            "total_conversations": profile_data.get("total_conversations"),
            "engagement_score": profile_data.get("engagement_score"),
            "admission_stage": profile_data.get("admission_stage"),
            "wants_counselor": profile_data.get("wants_counselor"),
            "followup_requested": profile_data.get("followup_requested"),
            "preferred_contact_time": profile_data.get("preferred_contact_time"),
            "memory_facts": json.dumps(profile_data.get("memory_facts", existing.get("memory_facts", {}))),
            "memory_confidence": json.dumps(profile_data.get("memory_confidence", existing.get("memory_confidence", {}))),
            "fact_history": json.dumps(profile_data.get("fact_history", existing.get("fact_history", [])))
        }
        result = await session.execute(text(query), params)
        await session.commit()
        return dict(result.mappings().first())

