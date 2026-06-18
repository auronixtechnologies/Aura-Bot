from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from models.student_lead import StudentLead
from models.support_ticket import SupportTicket
from models.lead_audit_log import LeadAuditLog

async def create_lead(
    session: AsyncSession,
    tenant_id: int,
    name: Optional[str],
    email: Optional[str],
    mobile: Optional[str],
    interested_course: Optional[str],
    city: Optional[str] = None,
    source: str = "chatbot",
    lead_status: str = "NEW",
    lead_score: str = "LOW"
) -> StudentLead:
    lead = StudentLead(
        tenant_id=tenant_id,
        name=name,
        email=email,
        mobile=mobile,
        interested_course=interested_course,
        city=city,
        source=source,
        lead_status=lead_status,
        lead_score=lead_score
    )
    session.add(lead)
    await session.commit()
    await session.refresh(lead)
    return lead

async def create_ticket(
    session: AsyncSession,
    tenant_id: int,
    student_name: Optional[str],
    email: Optional[str],
    phone: Optional[str],
    issue_category: Optional[str],
    issue_summary: Optional[str],
    chat_transcript: Optional[Dict[str, Any]] = None,
    status: str = "OPEN"
) -> SupportTicket:
    ticket = SupportTicket(
        tenant_id=tenant_id,
        student_name=student_name,
        email=email,
        phone=phone,
        issue_category=issue_category,
        issue_summary=issue_summary,
        chat_transcript=chat_transcript,
        status=status
    )
    session.add(ticket)
    await session.commit()
    await session.refresh(ticket)
    return ticket

async def get_leads(session: AsyncSession, tenant_id: int, limit: int = 100) -> List[Dict[str, Any]]:
    query = """
        SELECT id, tenant_id, name, email, mobile, interested_course, city, source, lead_status, lead_score, created_at
        FROM student_leads
        WHERE tenant_id = :tenant_id
        ORDER BY created_at DESC
        LIMIT :limit
    """
    result = await session.execute(text(query), {"tenant_id": tenant_id, "limit": limit})
    return [dict(row) for row in result.mappings().all()]

async def get_tickets(session: AsyncSession, tenant_id: int, limit: int = 100) -> List[Dict[str, Any]]:
    query = """
        SELECT id, tenant_id, student_name, email, phone, issue_category, issue_summary, status, assigned_to, chat_transcript, created_at
        FROM support_tickets
        WHERE tenant_id = :tenant_id
        ORDER BY created_at DESC
        LIMIT :limit
    """
    result = await session.execute(text(query), {"tenant_id": tenant_id, "limit": limit})
    return [dict(row) for row in result.mappings().all()]

async def get_open_tickets(session: AsyncSession, tenant_id: int, limit: int = 100) -> List[Dict[str, Any]]:
    query = """
        SELECT id, tenant_id, student_name, email, phone, issue_category, issue_summary, status, assigned_to, chat_transcript, created_at
        FROM support_tickets
        WHERE tenant_id = :tenant_id AND status = 'OPEN'
        ORDER BY created_at DESC
        LIMIT :limit
    """
    result = await session.execute(text(query), {"tenant_id": tenant_id, "limit": limit})
    return [dict(row) for row in result.mappings().all()]

async def get_high_priority_leads(session: AsyncSession, tenant_id: int, limit: int = 100) -> List[Dict[str, Any]]:
    query = """
        SELECT id, tenant_id, name, email, mobile, interested_course, city, source, lead_status, lead_score, created_at
        FROM student_leads
        WHERE tenant_id = :tenant_id AND lead_score = 'HIGH'
        ORDER BY created_at DESC
        LIMIT :limit
    """
    result = await session.execute(text(query), {"tenant_id": tenant_id, "limit": limit})
    return [dict(row) for row in result.mappings().all()]

async def get_pending_followups(session: AsyncSession, tenant_id: int) -> List[Dict[str, Any]]:
    # Leads not contacted for 48 hours (i.e. status = 'NEW' or 'CONTACTED' but no follow-up in last 48 hours)
    # If last_contacted_at is NULL, check created_at.
    query = """
        SELECT id, name, email, mobile, interested_course, lead_status, lead_score, created_at, last_contacted_at
        FROM student_leads
        WHERE tenant_id = :tenant_id
          AND lead_status NOT IN ('ENROLLED', 'LOST')
          AND (
              (last_contacted_at IS NULL AND created_at <= NOW() - INTERVAL '48 hours')
              OR
              (last_contacted_at <= NOW() - INTERVAL '48 hours')
          )
        ORDER BY created_at ASC
    """
    result = await session.execute(text(query), {"tenant_id": tenant_id})
    return [dict(row) for row in result.mappings().all()]

async def get_conversion_funnel(session: AsyncSession, tenant_id: int) -> Dict[str, Any]:
    # 1. Total visitors (chat sessions)
    vis_query = "SELECT COUNT(*) FROM chat_sessions WHERE tenant_id = :tenant_id"
    vis_res = await session.execute(text(vis_query), {"tenant_id": tenant_id})
    visitors = vis_res.scalar() or 0

    # 2. Leads count by status
    leads_query = """
        SELECT 
            COUNT(*) as total_leads,
            COUNT(CASE WHEN lead_status IN ('CONTACTED', 'INTERESTED', 'APPLICATION_STARTED', 'APPLICATION_SUBMITTED', 'ENROLLED') THEN 1 END) as contacted,
            COUNT(CASE WHEN lead_status IN ('APPLICATION_STARTED', 'APPLICATION_SUBMITTED', 'ENROLLED') THEN 1 END) as app_started,
            COUNT(CASE WHEN lead_status IN ('APPLICATION_SUBMITTED', 'ENROLLED') THEN 1 END) as app_submitted,
            COUNT(CASE WHEN lead_status = 'ENROLLED' THEN 1 END) as enrolled
        FROM student_leads
        WHERE tenant_id = :tenant_id
    """
    leads_res = await session.execute(text(leads_query), {"tenant_id": tenant_id})
    row = leads_res.mappings().first()

    total_leads = row["total_leads"] if row else 0
    contacted = row["contacted"] if row else 0
    app_started = row["app_started"] if row else 0
    app_submitted = row["app_submitted"] if row else 0
    enrolled = row["enrolled"] if row else 0

    conversion_rate = round((enrolled / total_leads * 100.0), 2) if total_leads > 0 else 0.0
    application_rate = round((app_started / total_leads * 100.0), 2) if total_leads > 0 else 0.0
    enrollment_rate = round((enrolled / total_leads * 100.0), 2) if total_leads > 0 else 0.0

    return {
        "funnel": {
            "visitors": visitors,
            "leads": total_leads,
            "contacted": contacted,
            "application_started": app_started,
            "application_submitted": app_submitted,
            "enrolled": enrolled
        },
        "metrics": {
            "total_leads": total_leads,
            "conversion_rate": conversion_rate,
            "application_rate": application_rate,
            "enrollment_rate": enrollment_rate
        }
    }

async def get_lead_by_email(session: AsyncSession, tenant_id: int, email: str) -> Optional[StudentLead]:
    result = await session.execute(
        select(StudentLead).where(StudentLead.tenant_id == tenant_id, StudentLead.email == email)
    )
    return result.scalars().first()

async def update_lead(
    session: AsyncSession,
    lead: StudentLead,
    name: Optional[str] = None,
    mobile: Optional[str] = None,
    interested_course: Optional[str] = None,
    city: Optional[str] = None,
    lead_status: Optional[str] = None,
    lead_score: Optional[str] = None
) -> StudentLead:
    if name:
        lead.name = name
    if mobile:
        lead.mobile = mobile
    if interested_course:
        lead.interested_course = interested_course
    if city:
        lead.city = city
    if lead_status:
        lead.lead_status = lead_status
    if lead_score:
        lead.lead_score = lead_score
    session.add(lead)
    await session.commit()
    await session.refresh(lead)
    return lead

async def create_lead_audit_log(
    session: AsyncSession,
    tenant_id: int,
    lead_id: int,
    source_chat_id: Optional[str]
) -> LeadAuditLog:
    log_entry = LeadAuditLog(
        tenant_id=tenant_id,
        lead_id=lead_id,
        source_chat_id=source_chat_id
    )
    session.add(log_entry)
    await session.commit()
    await session.refresh(log_entry)
    return log_entry

async def update_ticket(
    session: AsyncSession,
    tenant_id: int,
    ticket_id: int,
    status: Optional[str] = None,
    assigned_to: Optional[int] = None
) -> Optional[SupportTicket]:
    result = await session.execute(
        select(SupportTicket).where(SupportTicket.tenant_id == tenant_id, SupportTicket.id == ticket_id)
    )
    ticket = result.scalars().first()
    if not ticket:
        return None
    if status is not None:
        ticket.status = status
    if assigned_to is not None:
        ticket.assigned_to = assigned_to
    session.add(ticket)
    await session.commit()
    await session.refresh(ticket)
    return ticket

async def update_lead_status(
    session: AsyncSession,
    tenant_id: int,
    lead_id: int,
    lead_status: Optional[str] = None,
    lead_score: Optional[str] = None
) -> Optional[StudentLead]:
    result = await session.execute(
        select(StudentLead).where(StudentLead.tenant_id == tenant_id, StudentLead.id == lead_id)
    )
    lead = result.scalars().first()
    if not lead:
        return None
    if lead_status is not None:
        lead.lead_status = lead_status
    if lead_score is not None:
        lead.lead_score = lead_score
    session.add(lead)
    await session.commit()
    await session.refresh(lead)
    return lead


