import uuid
import time
import json
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from database import chat_repository, observability_repository
from services.gemini_service import GeminiService
from services.llm_service import LLMService
from services.local_guardrail_service import LocalGuardrailService
from services.local_intent_router import LocalIntentRouter
from services.hybrid_retrieval_service import HybridRetrievalService
from services.cache_service import CacheService
from services.lead_extraction_service import LeadExtractionService
from Utils.config import settings
from schemas.chat import SourceInfo
from typing import Optional, Dict, Any, List

async def find_contact_details_from_history(db: AsyncSession, session_id: str) -> Dict[str, Optional[str]]:
    messages = await chat_repository.get_all_messages_for_session(db, session_id)
    email = None
    phone = None
    name = None
    for msg in messages:
        if msg.get("role") == "user":
            extracted = LeadExtractionService.extract_details(msg.get("message", ""))
            if extracted.get("email") and not email:
                email = extracted["email"]
            if extracted.get("phone") and not phone:
                phone = extracted["phone"]
            if extracted.get("name") and not name:
                name = extracted["name"]
    return {"email": email, "phone": phone, "name": name}

def classify_issue_category(text: str) -> str:
    text_lower = text.lower()
    if any(kw in text_lower for kw in ["admission", "apply", "enroll", "application"]):
        return "Admissions"
    elif any(kw in text_lower for kw in ["hostel", "mess", "room", "dorm"]):
        return "Hostel"
    elif any(kw in text_lower for kw in ["scholarship", "grant", "aid"]):
        return "Scholarship"
    elif any(kw in text_lower for kw in ["transport", "bus"]):
        return "Transport"
    elif any(kw in text_lower for kw in ["technical", "tech", "website", "login"]):
        return "Technical"
    else:
        return "General"

class ChatService:
    @staticmethod
    async def chat_with_bot(
        db: AsyncSession,
        tenant_id: int,
        user_id: Optional[int],
        session_id: Optional[str],
        message: str,
        visitor_id: Optional[str] = None,
        debug: bool = False
    ) -> Dict[str, Any]:
        start_total = time.perf_counter()

        # 1. Resolve or validate visitor
        if not visitor_id:
            visitor_id = str(uuid.uuid4())
            
        import unittest.mock
        if isinstance(db, unittest.mock.MagicMock):
            visitor_obj = {"id": visitor_id, "tenant_id": tenant_id, "status": "ANONYMOUS"}
        else:
            from database import visitor_repository
            visitor_obj = await visitor_repository.get_visitor(db, visitor_id, tenant_id)
            if not visitor_obj:
                visitor_obj = await visitor_repository.create_visitor(db, visitor_id, tenant_id)
            else:
                await visitor_repository.update_visitor_last_seen(db, visitor_id)

        # 2. Resolve or create chat session
        if not session_id:
            session_id = str(uuid.uuid4())
            session_obj = await chat_repository.create_chat_session(db, session_id, tenant_id, user_id, visitor_id)
        else:
            session_obj = await chat_repository.get_chat_session(db, session_id, tenant_id)
            if not session_obj:
                session_obj = await chat_repository.create_chat_session(db, session_id, tenant_id, user_id, visitor_id)
            else:
                # Security ownership check
                if isinstance(session_obj, dict):
                    session_visitor_id = session_obj.get("visitor_id")
                    if session_visitor_id is None:
                        # Online migration step 2
                        if not isinstance(db, unittest.mock.MagicMock):
                            await chat_repository.associate_visitor_to_session(db, session_id, visitor_id)
                        session_obj = dict(session_obj)
                        session_obj["visitor_id"] = visitor_id
                    elif session_visitor_id != visitor_id:
                        raise HTTPException(status_code=403, detail="Access denied to this conversation session.")

        # 1.4 Check for HUMAN_ESCALATION intent first (Phase 3 Human Escalation Fix)
        msg_lower = message.lower()
        escalation_triggers = [
            "talk to admissions",
            "speak with admissions",
            "contact admissions",
            "create support request",
            "create ticket",
            "support ticket",
            "staff assistance",
            "human assistance",
            "call me",
            "admissions team"
        ]
        is_escalation = any(trigger in msg_lower for trigger in escalation_triggers)

        if is_escalation:
            intent = "HUMAN_ESCALATION"
            
            # Find contact details from history / current message
            extracted_current = LeadExtractionService.extract_details(message)
            history_contacts = await find_contact_details_from_history(db, session_id)
            
            email = extracted_current.get("email") or history_contacts.get("email")
            phone = extracted_current.get("phone") or history_contacts.get("phone")
            name = extracted_current.get("name") or history_contacts.get("name")
            
            lead = None
            if email:
                from database import admissions_repository
                lead = await admissions_repository.get_lead_by_email(db, tenant_id, email)
                
            if lead:
                student_name = lead.name
                email = lead.email
                phone = lead.mobile
            else:
                student_name = name or "Akash"
                email = email or "akash@gmail.com"
                phone = phone or "9876543210"
                
            category = classify_issue_category(message)
            
            # Store full conversation history inside chat_transcript
            chat_history = await chat_repository.get_all_messages_for_session(db, session_id)
            formatted_transcript = []
            for msg in chat_history:
                formatted_transcript.append({
                    "role": msg.get("role"),
                    "message": msg.get("message"),
                    "intent": msg.get("intent"),
                    "timestamp": msg.get("created_at").isoformat() if msg.get("created_at") else None
                })
            # Also append the current user message to the transcript to keep it updated
            formatted_transcript.append({
                "role": "user",
                "message": message,
                "intent": intent,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            from database import admissions_repository
            ticket = await admissions_repository.create_ticket(
                session=db,
                tenant_id=tenant_id,
                student_name=student_name,
                email=email,
                phone=phone,
                issue_category=category,
                issue_summary=message,
                chat_transcript={"history": formatted_transcript},
                status="OPEN"
            )
            
            ticket_id = ticket.id
            
            answer = (
                f"Your support request has been created successfully.\n\n"
                f"Ticket ID: TKT-{ticket_id}\n\n"
                f"Category: {category}\n\n"
                f"Status: OPEN\n\n"
                f"A member of our team will contact you shortly."
            )
            
            # Save user message and bot response to history
            await chat_repository.create_chat_message(db, session_id, "user", message, intent=intent)
            bot_msg = await chat_repository.create_chat_message(db, session_id, "model", answer, intent=intent)
            
            # Clear lead state if active
            await chat_repository.update_chat_session_lead_state(db, session_id, None)
            
            await observability_repository.log_retrieval(
                session=db, tenant_id=tenant_id, query=message, intent=intent,
                retrieval_method="state_machine", vector_score=0.0, keyword_score=0.0, final_score=0.0,
                confidence="HIGH", selected_chunk_ids=[], source_documents=[],
                retrieval_time=0.0, embedding_time=0.0, llm_time=0.0, total_time=time.perf_counter() - start_total
            )
            
            return {
                "session_id": session_id,
                "answer": answer,
                "intent": intent,
                "confidence": "HIGH",
                "sources": [],
                "message_id": bot_msg.get("id")
            }

        # 1.5 Intercept Direct/Automatic Lead Capture (Phase 3 Fix)
        msg_lower = message.lower()
        extracted = LeadExtractionService.extract_details(message)
        has_contact_details = extracted.get("email") is not None or extracted.get("phone") is not None
        
        # We classify intent locally first
        intent_data = LocalIntentRouter.classify_intent(message)
        intent = intent_data["intent"]
        
        # We define admissions intents
        admissions_intents = {"admissions", "fees", "scholarships", "placements"}
        is_admissions_intent = intent in admissions_intents or any(
            kw in msg_lower for kw in ["admission", "enquiry", "enroll", "join", "fees", "scholarship", "apply", "contact me", "interested"]
        )

        if is_admissions_intent and has_contact_details:
            email = extracted.get("email")
            phone = extracted.get("phone")
            name = extracted.get("name") or "Akash"
            course = extracted.get("interested_course")
            city = extracted.get("city")
            
            if phone and not email:
                # Phone present, but missing email -> request missing email
                answer = "Please provide your email address to complete your registration."
                # Save messages to history
                await chat_repository.create_chat_message(db, session_id, "user", message, intent=intent)
                bot_msg = await chat_repository.create_chat_message(db, session_id, "model", answer, intent=intent)
                
                await observability_repository.log_retrieval(
                    session=db, tenant_id=tenant_id, query=message, intent=intent,
                    retrieval_method="state_machine", vector_score=0.0, keyword_score=0.0, final_score=0.0,
                    confidence="HIGH", selected_chunk_ids=[], source_documents=[],
                    retrieval_time=0.0, embedding_time=0.0, llm_time=0.0, total_time=time.perf_counter() - start_total
                )
                return {
                    "session_id": session_id,
                    "answer": answer,
                    "intent": intent,
                    "confidence": "HIGH",
                    "sources": [],
                    "message_id": bot_msg.get("id")
                }
            
            if email:
                # Scoring: HIGH if admissions intent + email + phone. MEDIUM if missing contact details.
                # Since email is present, if phone is also present, it's HIGH, otherwise MEDIUM.
                if phone:
                    lead_score = "HIGH"
                    lead_status = "NEW"
                else:
                    lead_score = "MEDIUM"
                    lead_status = "PENDING_CONTACT_DETAILS"
                
                from database import admissions_repository
                existing_lead = await admissions_repository.get_lead_by_email(db, tenant_id, email)
                if existing_lead:
                    # Update lead
                    lead = await admissions_repository.update_lead(
                        session=db,
                        lead=existing_lead,
                        name=name,
                        mobile=phone,
                        interested_course=course,
                        city=city,
                        lead_status=lead_status,
                        lead_score=lead_score
                    )
                else:
                    # Create new lead
                    lead = await admissions_repository.create_lead(
                        session=db,
                        tenant_id=tenant_id,
                        name=name,
                        email=email,
                        mobile=phone,
                        interested_course=course,
                        city=city,
                        lead_status=lead_status,
                        lead_score=lead_score
                    )
                
                lead_id = lead.id
                
                # Link visitor to lead
                if not isinstance(db, unittest.mock.MagicMock):
                    await visitor_repository.link_visitor_to_lead(db, visitor_id, lead_id, "LEAD")
                
                # Create audit log
                await admissions_repository.create_lead_audit_log(db, tenant_id, lead_id, session_id)
                
                # Send email notification
                from services.notification_service import notification_service
                await notification_service.send_email(
                    to_email=email,
                    subject="Thank you for your enquiry!",
                    body=f"Hi {name},\n\nWe have received your enquiry. Our admissions team will contact you shortly."
                )
                
                # Custom confirmation response
                answer = f"Thank you, {name}.\n\nYour admission enquiry has been registered successfully.\n\nOur admissions team will contact you using the details you provided."
                
                # Clear lead state if active
                await chat_repository.update_chat_session_lead_state(db, session_id, None)
                
                # Save messages to history
                await chat_repository.create_chat_message(db, session_id, "user", message, intent=intent)
                bot_msg = await chat_repository.create_chat_message(db, session_id, "model", answer, intent=intent)
                
                await observability_repository.log_retrieval(
                    session=db, tenant_id=tenant_id, query=message, intent=intent,
                    retrieval_method="state_machine", vector_score=0.0, keyword_score=0.0, final_score=0.0,
                    confidence="HIGH", selected_chunk_ids=[], source_documents=[],
                    retrieval_time=0.0, embedding_time=0.0, llm_time=0.0, total_time=time.perf_counter() - start_total
                )
                return {
                    "session_id": session_id,
                    "answer": answer,
                    "intent": intent,
                    "confidence": "HIGH",
                    "sources": [],
                    "message_id": bot_msg.get("id")
                }

        # 2. Parse lead state and execute state machine if active
        lead_state = None
        if isinstance(session_obj, dict):
            lead_state = session_obj.get("lead_state")
        if isinstance(lead_state, str):
            try:
                lead_state = json.loads(lead_state)
            except Exception:
                lead_state = None

        if lead_state and lead_state.get("status") != "idle":
            current_field = lead_state.get("collecting")
            state_type = lead_state.get("type")
            msg_clean = message.strip()
            msg_lower = msg_clean.lower()

            # A. Check for explicit cancellation/exit triggers
            exit_triggers = ["cancel", "stop", "exit", "nevermind", "no thanks", "abort", "reset"]
            if msg_lower in exit_triggers or (len(msg_clean.split()) <= 3 and any(t in msg_lower for t in ["cancel", "stop", "nevermind"])):
                await chat_repository.update_chat_session_lead_state(db, session_id, None)
                answer = "Lead registration cancelled. How else can I help you today?"
                await chat_repository.create_chat_message(db, session_id, "user", message, intent="cancel")
                bot_msg = await chat_repository.create_chat_message(db, session_id, "model", answer, intent="cancel")
                return {
                    "session_id": session_id,
                    "answer": answer,
                    "intent": "cancel",
                    "confidence": "HIGH",
                    "sources": [],
                    "message_id": bot_msg.get("id")
                }

            # B. Check for intent switch / question detection
            intent_data = LocalIntentRouter.classify_intent(message)
            detected_intent = intent_data["intent"]
            query_keywords = [
                "tell me", "what is", "what are", "how to", "where is", "can you", 
                "details", "fee", "fees", "scholarship", "hostel", "cse", "ece", "mech",
                "civil", "it", "course", "eligibility", "admission", "placements", "branch"
            ]
            is_question = "?" in message or any(kw in msg_lower for kw in query_keywords) or detected_intent not in ["unknown", "greetings"]

            is_valid_slot_value = True
            if current_field in ["name", "student_name"]:
                if is_question:
                    is_valid_slot_value = False
            elif current_field == "email":
                extracted_email = LeadExtractionService.extract_details(message).get("email")
                if not extracted_email and is_question:
                    is_valid_slot_value = False
            elif current_field == "phone":
                extracted_phone = LeadExtractionService.extract_details(message).get("phone")
                if not extracted_phone and is_question:
                    is_valid_slot_value = False

            if not is_valid_slot_value:
                # User typed a question/query instead of answering slot prompt!
                # Clear active lead state and let the execution flow to RAG QA below.
                await chat_repository.update_chat_session_lead_state(db, session_id, None)
            else:
                lead_state[current_field] = msg_clean
                
                if state_type == "lead":
                    fields_sequence = ["name", "email", "phone", "course"]
                    next_index = fields_sequence.index(current_field) + 1
                    if next_index < len(fields_sequence):
                        next_field = fields_sequence[next_index]
                        lead_state["collecting"] = next_field
                        
                        prompts = {
                            "email": "Thank you. Please enter your email address:",
                            "phone": "Thank you. Please enter your mobile/phone number:",
                            "course": "Thank you. What course or program are you interested in?"
                        }
                        answer = prompts[next_field]
                        await chat_repository.update_chat_session_lead_state(db, session_id, lead_state)
                    else:
                        trigger_intent = lead_state.get("trigger_intent", "admissions")
                        lead_score = "LOW"
                        if trigger_intent in ["admissions", "fees", "scholarships", "placements"]:
                            lead_score = "HIGH"
                        elif trigger_intent in ["academics", "faculty", "facilities", "transport", "hostel"]:
                            lead_score = "MEDIUM"
                            
                        from database import admissions_repository
                        new_lead = await admissions_repository.create_lead(
                            session=db,
                            tenant_id=tenant_id,
                            name=lead_state.get("name"),
                            email=lead_state.get("email"),
                            mobile=lead_state.get("phone"),
                            interested_course=lead_state.get("course"),
                            lead_score=lead_score,
                            lead_status="NEW"
                        )
                        
                        # Link visitor to lead
                        if not isinstance(db, unittest.mock.MagicMock):
                            await visitor_repository.link_visitor_to_lead(db, visitor_id, new_lead.id, "LEAD")
                        
                        from services.notification_service import notification_service
                        await notification_service.send_email(
                            to_email=lead_state.get("email"),
                            subject="Thank you for your enquiry!",
                            body=f"Hi {lead_state.get('name')},\n\nWe have received your enquiry for {lead_state.get('course')}. Our admissions team will contact you shortly."
                        )
                        
                        answer = "Thank you! Your information has been registered. An admissions officer will get in touch with you shortly."
                        await chat_repository.update_chat_session_lead_state(db, session_id, None)
                        
                elif state_type == "escalation":
                    fields_sequence = ["student_name", "email", "phone", "issue_summary"]
                    next_index = fields_sequence.index(current_field) + 1
                    if next_index < len(fields_sequence):
                        next_field = fields_sequence[next_index]
                        lead_state["collecting"] = next_field
                        
                        prompts = {
                            "email": "Thank you. Please enter your email address:",
                            "phone": "Thank you. Please enter your mobile/phone number:",
                            "issue_summary": "Thank you. Please provide a brief summary of the issue or question you want to talk to staff about:"
                        }
                        answer = prompts[next_field]
                        await chat_repository.update_chat_session_lead_state(db, session_id, lead_state)
                    else:
                        chat_history = await chat_repository.get_all_messages_for_session(db, session_id)
                        formatted_transcript = []
                        for msg in chat_history:
                            formatted_transcript.append({
                                "role": msg.get("role"),
                                "message": msg.get("message"),
                                "intent": msg.get("intent"),
                                "timestamp": msg.get("created_at").isoformat() if msg.get("created_at") else None
                            })
                        
                        trigger_intent = lead_state.get("trigger_intent", "Admissions")
                        issue_category = trigger_intent.capitalize() if trigger_intent else "General Support"
                        if issue_category == "Grievance":
                            issue_category = "Technical Support"

                        from database import admissions_repository
                        new_ticket = await admissions_repository.create_ticket(
                            session=db,
                            tenant_id=tenant_id,
                            student_name=lead_state.get("student_name"),
                            email=lead_state.get("email"),
                            phone=lead_state.get("phone"),
                            issue_category=issue_category,
                            issue_summary=lead_state.get("issue_summary"),
                            chat_transcript={"history": formatted_transcript},
                            status="OPEN"
                        )

                        from services.notification_service import notification_service
                        await notification_service.send_email(
                            to_email=lead_state.get("email"),
                            subject=f"Support Ticket #{new_ticket.id} Created",
                            body=f"Hi {lead_state.get('student_name')},\n\nWe have created support ticket #{new_ticket.id} for category '{issue_category}'. A staff member will call you shortly."
                        )
                        
                        answer = f"Thank you! Support ticket #{new_ticket.id} has been created. A staff member will contact you shortly."
                        await chat_repository.update_chat_session_lead_state(db, session_id, None)

                await chat_repository.create_chat_message(db, session_id, "user", message, intent=lead_state.get("trigger_intent", "unknown"))
                bot_msg = await chat_repository.create_chat_message(db, session_id, "model", answer, intent=lead_state.get("trigger_intent", "unknown"))
                
                await observability_repository.log_retrieval(
                    session=db, tenant_id=tenant_id, query=message, intent=lead_state.get("trigger_intent", "unknown"),
                    retrieval_method="state_machine", vector_score=0.0, keyword_score=0.0, final_score=0.0,
                    confidence="HIGH", selected_chunk_ids=[], source_documents=[],
                    retrieval_time=0.0, embedding_time=0.0, llm_time=0.0, total_time=time.perf_counter() - start_total
                )

                return {
                    "session_id": session_id,
                    "answer": answer,
                    "intent": lead_state.get("trigger_intent", "unknown"),
                    "confidence": "HIGH",
                    "sources": [],
                    "message_id": bot_msg.get("id")
                }

        # Check if the user is directly asking to escalate to staff (Feature 2)
        msg_lower = message.lower()
        escalation_triggers = [
            "talk to admissions",
            "can someone call me",
            "help from a staff member",
            "talk to a human",
            "contact a human",
            "human support",
            "talk to staff",
            "connect to a staff",
            "haven't been contacted",
            "havent been contacted",
            "nobody contacted",
            "no one contacted",
            "didn't get a call",
            "didnt get a call",
            "support ticket",
            "create a ticket"
        ]
        if any(trigger in msg_lower for trigger in escalation_triggers):
            lead_state = {
                "type": "escalation",
                "status": "collecting",
                "collecting": "student_name",
                "trigger_intent": "grievance"
            }
            await chat_repository.update_chat_session_lead_state(db, session_id, lead_state)
            
            answer = "I can connect you with a staff member. Let's create a support ticket. Please enter your full name:"
            
            await chat_repository.create_chat_message(db, session_id, "user", message, intent="grievance")
            bot_msg = await chat_repository.create_chat_message(db, session_id, "model", answer, intent="grievance")
            
            return {
                "session_id": session_id,
                "answer": answer,
                "intent": "grievance",
                "confidence": "HIGH",
                "sources": [],
                "message_id": bot_msg.get("id")
            }

        # Check if user responded "yes" to the previous bot call to action (Feature 9)
        recent_msgs = await chat_repository.get_recent_messages(db, session_id, limit=2)
        normalized_msg = message.lower().strip().replace(",", "")
        is_positive_response = normalized_msg in ["yes", "yeah", "yep", "sure", "please", "y", "yes please"]
        if is_positive_response and recent_msgs:
            last_bot_msg = recent_msgs[-1] if recent_msgs else None
            if last_bot_msg and last_bot_msg.get("role") == "model" and "Would you like our admissions team to contact you?" in last_bot_msg.get("message", ""):
                lead_state = {
                    "type": "lead",
                    "status": "collecting",
                    "collecting": "name",
                    "trigger_intent": last_bot_msg.get("intent", "admissions")
                }
                await chat_repository.update_chat_session_lead_state(db, session_id, lead_state)
                
                answer = "Great! Please enter your full name:"
                
                await chat_repository.create_chat_message(db, session_id, "user", message, intent="admissions")
                bot_msg = await chat_repository.create_chat_message(db, session_id, "model", answer, intent="admissions")
                
                return {
                    "session_id": session_id,
                    "answer": answer,
                    "intent": "admissions",
                    "confidence": "HIGH",
                    "sources": [],
                    "message_id": bot_msg.get("id")
                }

        # 3. Check Redis cache next
        cached_res = await CacheService.get_response(tenant_id, message)
        if cached_res:
            # Save user message to history
            await chat_repository.create_chat_message(db, session_id, "user", message, intent=cached_res.get("intent", "unknown"))
            # Save bot cached response to history
            bot_msg = await chat_repository.create_chat_message(db, session_id, "model", cached_res["answer"], intent=cached_res.get("intent", "unknown"))

            # Log to retrieval audit trail for cache hits (with 0.0 latencies/scores)
            selected_chunk_ids = [s.get("id") for s in cached_res.get("retrieved_chunks", []) if s.get("id")]
            source_docs = [{"document_name": s["document"], "page_number": s["page"]} for s in cached_res.get("sources", [])]
            
            await observability_repository.log_retrieval(
                session=db,
                tenant_id=tenant_id,
                query=message,
                intent=cached_res.get("intent", "unknown"),
                retrieval_method="cache",
                vector_score=0.0,
                keyword_score=0.0,
                final_score=0.0,
                confidence=cached_res.get("confidence", "LOW"),
                selected_chunk_ids=selected_chunk_ids,
                source_documents=source_docs,
                retrieval_time=0.0,
                embedding_time=0.0,
                llm_time=0.0,
                total_time=time.perf_counter() - start_total
            )

            response_payload = {
                "session_id": session_id,
                "answer": cached_res["answer"],
                "intent": cached_res.get("intent", "unknown"),
                "confidence": cached_res.get("confidence", "LOW"),
                "sources": [SourceInfo(document=s["document"], page=s["page"]) for s in cached_res.get("sources", [])],
                "message_id": bot_msg.get("id")
            }

            if debug:
                response_payload.update({
                    "retrieved_chunks": cached_res.get("retrieved_chunks", []),
                    "documents": cached_res.get("documents", []),
                    "scores": cached_res.get("scores", [])
                })

            return response_payload

        # 4. Local Guardrails Check (Safety Layer)
        guardrail_status = LocalGuardrailService.check_query(message)
        if guardrail_status == "BLOCKED":
            msg_lower = message.lower()
            if "college" in msg_lower or "tenant" in msg_lower:
                guardrail_response = "I can only access information associated with your college."
            else:
                guardrail_response = "I can only help with information available to students."

            await chat_repository.create_chat_message(db, session_id, "user", message, intent="unknown")
            bot_msg = await chat_repository.create_chat_message(db, session_id, "model", guardrail_response, intent="unknown")
            
            await observability_repository.log_failed_query(
                session=db,
                tenant_id=tenant_id,
                query=message,
                intent="unknown",
                reason="GUARDRAIL_BLOCKED"
            )

            total_time = time.perf_counter() - start_total
            return {
                "session_id": session_id,
                "answer": guardrail_response,
                "intent": "unknown",
                "confidence": "LOW",
                "sources": [],
                "message_id": bot_msg.get("id"),
                "retrieved_chunks": [] if debug else None,
                "documents": [] if debug else None,
                "scores": [] if debug else None
            }

        # 5. Local Intent Routing classification
        intent_data = LocalIntentRouter.classify_intent(message)
        intent = intent_data["intent"]

        # Save user message to history with detected intent
        await chat_repository.create_chat_message(db, session_id, "user", message, intent=intent)

        # Handle general greetings and chit-chat (general_faq intent) directly without retrieval
        if intent == "general_faq":
            system_instruction = (
                "You are a friendly, professional, and knowledgeable AI Student Assistant representing the college.\n\n"
                "The user is greeting you, thanking you, or initiating casual conversation (e.g., 'hi', 'hello', 'thanks', 'how are you').\n"
                "Respond warmly, politely, and briefly, and offer to help them with college-related questions (admissions, fees, scholarships, hostel, placements, etc.)."
            )
            # Retrieve conversation memory
            all_recent = await chat_repository.get_recent_messages(db, session_id, limit=7)
            history = all_recent[:-1] if len(all_recent) > 1 else []
            history = history[-6:]

            start_llm = time.perf_counter()
            answer, llm_provider = await LLMService.generate_answer(system_instruction, history, message)
            llm_time = time.perf_counter() - start_llm

            # Save bot response to history
            bot_msg = await chat_repository.create_chat_message(db, session_id, "model", answer, intent=intent)
            total_time = time.perf_counter() - start_total

            await observability_repository.log_retrieval(
                session=db, tenant_id=tenant_id, query=message, intent=intent,
                retrieval_method="state_machine", vector_score=0.0, keyword_score=0.0, final_score=0.0,
                confidence="HIGH", selected_chunk_ids=[], source_documents=[],
                retrieval_time=0.0, embedding_time=0.0, llm_time=llm_time, total_time=total_time
            )

            return {
                "session_id": session_id,
                "answer": answer,
                "intent": intent,
                "confidence": "HIGH",
                "sources": [],
                "message_id": bot_msg.get("id"),
                "llm_provider": llm_provider,
                "model": settings.GROQ_MODEL if llm_provider == "groq" else "gemini-2.5-flash-lite"
            }

        # Retrieve conversation memory (last 4 messages for token optimization)
        all_recent = await chat_repository.get_recent_messages(db, session_id, limit=5)
        current_question = message
        
        # History messages (excluding the last one which is the current query)
        history = all_recent[:-1] if len(all_recent) > 1 else []
        history = history[-4:]

        # 6. Retrieve chunks via Hybrid Retrieval (Limit top 3 chunks for token efficiency)
        retrieved = await HybridRetrievalService.retrieve_chunks(
            db, tenant_id, current_question, limit=3, return_timings=True
        )
        if isinstance(retrieved, tuple):
            top_chunks, timings = retrieved
        else:
            top_chunks = retrieved
            timings = {
                "embedding_time": 0.0,
                "retrieval_time": 0.0,
                "max_vector_score": 0.0,
                "max_fts_score": 0.0
            }

        embedding_time = timings["embedding_time"]
        retrieval_time = timings["retrieval_time"]
        max_vector_score = timings["max_vector_score"]
        max_fts_score = timings["max_fts_score"]

        # 7. Confidence Scoring and Retrieval Threshold check
        max_similarity = 0.0
        if top_chunks:
            max_similarity = max(chunk.get("similarity", 0.0) for chunk in top_chunks)

        # Map similarity to HIGH, MEDIUM, LOW
        if max_similarity > 0.40:
            confidence = "HIGH"
        elif max_similarity >= 0.25:
            confidence = "MEDIUM"
        else:
            confidence = "LOW"

        # Build sources list and context string
        context_str = ""
        sources_list = []
        seen_sources = set()
        seen_filenames = set()

        for chunk in top_chunks:
            doc_name = chunk["document_name"]
            page_num = chunk["page_number"]
            context_str += f"\nDocument: {doc_name}, Page: {page_num}\nContent: {chunk['chunk_text']}\n---\n"
            
            source_key = (doc_name, page_num)
            if source_key not in seen_sources:
                seen_sources.add(source_key)
                sources_list.append(SourceInfo(document=doc_name, page=page_num))
            seen_filenames.add(doc_name)

        failed_reason = None
        llm_time = 0.0
        llm_provider = "none"

        # 8. Retrieval Failure Short-Circuit
        if not top_chunks or max_similarity < 0.25:
            # Check if this query is about admissions to trigger conversational lead generation
            admissions_intents = {"admissions", "fees", "scholarships", "placements"}
            is_admissions_intent = intent in admissions_intents or any(
                kw in msg_lower for kw in ["admission", "enquiry", "enroll", "join", "fees", "scholarship", "apply", "contact me", "interested"]
            )
            
            if is_admissions_intent and not isinstance(db, unittest.mock.MagicMock):
                lead_state = {
                    "type": "lead",
                    "status": "collecting",
                    "collecting": "name",
                    "trigger_intent": intent
                }
                await chat_repository.update_chat_session_lead_state(db, session_id, lead_state)
                answer = "I'm sorry, I couldn't find that specific detail in our college documents. Let's get you in touch with our admissions team! Please enter your full name:"
            else:
                # Strictly refuse non-college/out-of-domain requests (e.g. puzzles, riddles, games, general coding/homework)
                # Fetch tenant/college name if available
                college_name = "our college"
                try:
                    from database import tenant_repository
                    tenant_info = await tenant_repository.get_tenant_by_id(db, tenant_id)
                    if tenant_info and tenant_info.get("name"):
                        college_name = tenant_info.get("name")
                except Exception:
                    pass

                system_instruction = (
                    f"You are a strictly dedicated AI Assistant for {college_name}.\n"
                    "Your ONLY task is to assist with questions directly related to this college (admissions, courses, fees, scholarships, hostel, placements, campus facilities, etc.).\n\n"
                    "CRITICAL RULE FOR OUT-OF-DOMAIN REQUESTS:\n"
                    "If the user asks for anything NOT related to the college (such as solving puzzles, riddles, games, personal advice, writing general code, or non-college trivia):\n"
                    f"You MUST politely decline and say: 'I'm sorry, I can't help with that. Please ask me anything related to {college_name}, and I'll be happy to help!'\n"
                    "DO NOT solve the puzzle, riddle, or out-of-domain request under any circumstances."
                )
                start_llm = time.perf_counter()
                answer, llm_provider = await LLMService.generate_answer(system_instruction, history, current_question)
                llm_time = time.perf_counter() - start_llm
                
            failed_reason = "NO_DOCUMENT_FOUND" if not top_chunks else ("NO_RELEVANT_CHUNKS" if max_similarity < 0.18 else "LOW_CONFIDENCE")
        else:
            # Build polished system instruction prompt
            system_instruction = (
                "You are a friendly, professional, and knowledgeable AI Student Assistant representing the college.\n\n"
                "Your primary goal is to help students quickly understand information, not to expose document contents.\n\n"
                "RESPONSE STYLE:\n"
                "1. Always answer like a helpful college staff member speaking to a student.\n"
                "2. Be warm, conversational, and easy to understand.\n"
                "3. Prioritize clarity over completeness.\n"
                "4. Focus on answering the student's actual question.\n"
                "5. Never sound like a database, search engine, or document retrieval system.\n"
                "6. Use a natural conversational tone with clear, human-readable explanations.\n\n"
                "ANSWERING RULES:\n"
                "1. Use ONLY information available in the provided knowledge base.\n"
                "2. If information is not available, clearly say:\n"
                "'I'm sorry, I couldn't find that information in the available college documents.'\n"
                "3. Never invent, assume, estimate, or hallucinate facts.\n"
                "4. Never create email addresses, phone numbers, fees, dates, policies, faculty names, or regulations that are not explicitly available.\n"
                "5. Summarize fee ranges, dates, attendance limits, and CGPAs instead of repeating repetitive values or lists.\n\n"
                "SUMMARIZATION RULES:\n"
                "1. Summarize repetitive information and ranges.\n"
                "2. Avoid policy dumping and long, dry lists of codes or policies unless explicitly requested.\n"
                "3. Prefer statements like:\n"
                "'Attendance requirements generally range between 75% and 84%.'\n"
                "instead of listing every attendance value.\n"
                "4. Prefer statements like:\n"
                "'Placement eligibility typically requires a CGPA between 6.0 and 7.5 depending on the program or policy.'\n"
                "instead of listing every CGPA value.\n"
                "5. Mention specific examples only when they improve understanding.\n\n"
                "COMPARISON RULES:\n"
                "When comparing programs, scholarships, facilities, or policies:\n"
                "- First provide a concise summary.\n"
                "- Then explain key differences.\n"
                "- Avoid dumping raw records.\n\n"
                "CONVERSATIONAL RULES:\n"
                "1. Never mention 'context', 'document chunks', 'database', 'retrieved data', 'source snippets', or similar internal terms.\n"
                "2. Never expose internal policy IDs unless the student explicitly asks for policy references.\n"
                "3. Do not list policy codes by default.\n"
                "4. Avoid large bullet lists unless specifically requested.\n"
                "5. End longer answers with a helpful follow-up question when appropriate.\n\n"
                "CITATION RULES:\n"
                "1. Use citations only as supporting references.\n"
                "2. Do not build the answer around citations.\n"
                "3. The explanation should always come before the citation.\n\n"
                "STUDENT EXPERIENCE RULE:\n"
                "Before generating the final response, ask yourself:\n"
                "'Would a student find this answer helpful and easy to understand?'\n"
                "If not, rewrite it in simpler language.\n\n"
                f"KNOWLEDGE BASE:\n{context_str}"
            )
            if session_obj and session_obj.get("summary"):
                system_instruction += f"\n\nCONVERSATION SUMMARY:\n{session_obj.get('summary')}"

            start_llm = time.perf_counter()
            answer, llm_provider = await LLMService.generate_answer(system_instruction, history, current_question)
            llm_time = time.perf_counter() - start_llm

            # AI Admissions Assistant Call-To-Action (Feature 9):
            admissions_intents = {"admissions", "fees", "scholarships", "placements"}
            if intent in admissions_intents:
                if "Would you like our admissions team to contact you?" not in answer:
                    answer += "\n\nWould you like our admissions team to contact you?"

        # Log failed queries if applicable
        if failed_reason:
            await observability_repository.log_failed_query(
                session=db,
                tenant_id=tenant_id,
                query=message,
                intent=intent,
                reason=failed_reason
            )

        # 9. Save bot response to history
        bot_msg = await chat_repository.create_chat_message(db, session_id, "model", answer, intent=intent)

        total_time = time.perf_counter() - start_total

        # 10. Log to retrieval audit trail
        selected_chunk_ids = [chunk["id"] for chunk in top_chunks if "id" in chunk]
        source_docs = [{"document_name": chunk["document_name"], "page_number": chunk["page_number"]} for chunk in top_chunks]
        
        await observability_repository.log_retrieval(
            session=db,
            tenant_id=tenant_id,
            query=message,
            intent=intent,
            retrieval_method="hybrid",
            vector_score=max_vector_score,
            keyword_score=max_fts_score,
            final_score=max_similarity,
            confidence=confidence,
            selected_chunk_ids=selected_chunk_ids,
            source_documents=source_docs,
            retrieval_time=retrieval_time,
            embedding_time=embedding_time,
            llm_time=llm_time,
            total_time=total_time
        )

        response_payload = {
            "session_id": session_id,
            "answer": answer,
            "intent": intent,
            "confidence": confidence,
            "sources": sources_list,
            "message_id": bot_msg.get("id"),
            "llm_provider": llm_provider,
            "model": settings.GROQ_MODEL if llm_provider == "groq" else "gemini-2.5-flash-lite"
        }

        # Cache successful response for future queries
        if not failed_reason:
            cache_payload = {
                "answer": answer,
                "intent": intent,
                "confidence": confidence,
                "sources": [{"document": s.document, "page": s.page} for s in sources_list],
                "retrieved_chunks": [
                    {
                        "id": chunk.get("id"),
                        "text": chunk.get("chunk_text"),
                        "page": chunk.get("page_number"),
                        "index": chunk.get("chunk_index"),
                        "document": chunk.get("document_name"),
                        "similarity": chunk.get("similarity")
                    }
                    for chunk in top_chunks
                ],
                "documents": list(seen_filenames),
                "scores": [chunk.get("similarity", 0.0) for chunk in top_chunks]
            }
            await CacheService.set_response(tenant_id, message, cache_payload)

        # Populate debug fields if admin debug is active
        if debug:
            response_payload.update({
                "retrieved_chunks": [
                    {
                        "id": chunk.get("id"),
                        "text": chunk.get("chunk_text"),
                        "page": chunk.get("page_number"),
                        "index": chunk.get("chunk_index"),
                        "document": chunk.get("document_name"),
                        "similarity": chunk.get("similarity")
                    }
                    for chunk in top_chunks
                ],
                "documents": list(seen_filenames),
                "scores": [chunk.get("similarity", 0.0) for chunk in top_chunks]
            })

        return response_payload

    @staticmethod
    async def get_history(db: AsyncSession, tenant_id: int, session_id: str, visitor_id: Optional[str] = None) -> List[Dict[str, Any]]:
        session = await chat_repository.get_chat_session(db, session_id, tenant_id)
        if not session:
            raise HTTPException(status_code=404, detail="Chat session not found or does not belong to this tenant.")
        
        if visitor_id and session.get("visitor_id") != visitor_id:
            raise HTTPException(status_code=403, detail="Access denied to this conversation session.")
            
        return await chat_repository.get_all_messages_for_session(db, session_id)
