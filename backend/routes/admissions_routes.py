from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from Utils import dependencies as deps
from database import admissions_repository
from schemas.admissions import LeadCreate, LeadResponse, TicketCreate, TicketResponse, LeadUpdate, TicketUpdate

router = APIRouter()

@router.post("/tickets", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    ticket_data: TicketCreate,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant)
):
    """
    Public or chatbot endpoint to create a support ticket.
    Resolves tenant from subdomain header and enforces isolation.
    """
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Tenant header is required."
        )
    ticket = await admissions_repository.create_ticket(
        session=db,
        tenant_id=tenant["id"],
        student_name=ticket_data.student_name,
        email=ticket_data.email,
        phone=ticket_data.phone,
        issue_category=ticket_data.issue_category,
        issue_summary=ticket_data.issue_summary
    )
    return ticket

@router.get("/leads", response_model=List[LeadResponse])
async def get_leads(
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_active_user)
):
    """
    Admin endpoint to list all student leads for the tenant.
    """
    if not tenant:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    return await admissions_repository.get_leads(db, tenant["id"], limit)

@router.get("/tickets", response_model=List[TicketResponse])
async def get_tickets(
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_active_user)
):
    """
    Admin endpoint to list all support tickets for the tenant.
    """
    if not tenant:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    return await admissions_repository.get_tickets(db, tenant["id"], limit)

@router.get("/tickets/open", response_model=List[TicketResponse])
async def get_open_tickets(
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_active_user)
):
    """
    Admin endpoint to list all open support tickets.
    """
    if not tenant:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    return await admissions_repository.get_open_tickets(db, tenant["id"], limit)

@router.get("/leads/high-priority", response_model=List[LeadResponse])
async def get_high_priority_leads(
    limit: int = 100,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_active_user)
):
    """
    Admin endpoint to retrieve HIGH priority leads.
    """
    if not tenant:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    return await admissions_repository.get_high_priority_leads(db, tenant["id"], limit)

@router.get("/followups")
async def get_followups(
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_active_user)
):
    """
    Admin endpoint to view pending follow-ups (leads not contacted for 48 hours).
    """
    if not tenant:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    return await admissions_repository.get_pending_followups(db, tenant["id"])

@router.get("/conversion-funnel")
async def get_conversion_funnel(
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_active_user)
):
    """
    Admin endpoint to retrieve conversion funnel count and conversion/enrollment rate percentages.
    """
    if not tenant:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    return await admissions_repository.get_conversion_funnel(db, tenant["id"])

@router.put("/tickets/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_active_user)
):
    """
    Admin endpoint to update support ticket status and/or assignment.
    """
    if not tenant:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    ticket = await admissions_repository.update_ticket(
        session=db,
        tenant_id=tenant["id"],
        ticket_id=ticket_id,
        status=payload.status,
        assigned_to=payload.assigned_to
    )
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found.")
    return ticket

@router.put("/leads/{lead_id}", response_model=LeadResponse)
async def update_lead(
    lead_id: int,
    payload: LeadUpdate,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    admin_user: dict = Depends(deps.get_current_active_user)
):
    """
    Admin endpoint to update student lead status and/or score.
    """
    if not tenant:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="X-Tenant header is required.")
    lead = await admissions_repository.update_lead_status(
        session=db,
        tenant_id=tenant["id"],
        lead_id=lead_id,
        lead_status=payload.lead_status,
        lead_score=payload.lead_score
    )
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found.")
    return lead
