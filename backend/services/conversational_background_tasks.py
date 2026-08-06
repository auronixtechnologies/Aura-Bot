"""Background tasks for async title, summary, and insight generation."""

from sqlalchemy.ext.asyncio import AsyncSession
from database import chat_repository, insights_repository
from services.gemini_service import GeminiService
from services.llm_service import LLMService
from Utils.config import settings
from typing import Dict, Any, List

class ConversationalBackgroundTasks:
    @staticmethod
    async def process_background_jobs(
        db: AsyncSession,
        session_id: str,
        tenant_id: int,
        message: str
    ) -> None:
        try:
            # 1. Fetch current session state
            session_obj = await chat_repository.get_chat_session(db, session_id, tenant_id)
            if not session_obj:
                return

            message_count = session_obj.get("message_count", 0)
            token_count = session_obj.get("estimated_token_count", 0)
            current_title = session_obj.get("title")
            current_summary = session_obj.get("summary")

            # 2. Asynchronous Title Generation (only once)
            if not current_title:
                # We need all messages to check character and count limits
                messages = await chat_repository.get_all_messages_for_session(db, session_id)
                user_msgs = [m for m in messages if m.get("role") == "user"]
                
                total_char_len = sum(len(m.get("message", "")) for m in user_msgs)
                
                if (len(user_msgs) >= settings.TITLE_MINIMUM_MESSAGE_COUNT and 
                    total_char_len >= settings.TITLE_MINIMUM_CHARACTER_COUNT):
                    # Generate title using the first user message
                    first_msg = user_msgs[0].get("message", "")
                    generated_title, _ = await LLMService.generate_title(first_msg)
                    await chat_repository.update_session_summary_and_title(
                        db, session_id, title=generated_title
                    )

            # 3. Asynchronous Summary Generation
            # If threshold is hit
            if (message_count >= settings.SUMMARY_MESSAGE_THRESHOLD or 
                token_count >= settings.SUMMARY_TOKEN_THRESHOLD):
                # Retrieve all messages to generate new summary
                messages = await chat_repository.get_all_messages_for_session(db, session_id)
                # Take recent messages since the last summary (or the whole history for first time)
                generated_summary, _ = await LLMService.generate_summary(current_summary, messages)
                await chat_repository.update_session_summary_and_title(
                    db, session_id, summary=generated_summary
                )

            # 4. CRM Insights Extraction
            messages = await chat_repository.get_all_messages_for_session(db, session_id)
            extracted_insights = await LLMService.extract_insights(messages)
            
            await insights_repository.create_insight(
                session=db,
                session_id=session_id,
                interested_course=extracted_insights.get("interested_course"),
                budget=extracted_insights.get("budget"),
                hostel_requirement=extracted_insights.get("hostel_requirement"),
                scholarship_interest=extracted_insights.get("scholarship_interest"),
                marks=extracted_insights.get("marks"),
                city=extracted_insights.get("city"),
                preferred_language=extracted_insights.get("preferred_language"),
                lead_score=extracted_insights.get("lead_score", 0),
                sentiment=extracted_insights.get("sentiment"),
                intent=extracted_insights.get("intent"),
                last_topic=extracted_insights.get("last_topic")
            )

        except Exception as e:
            print(f"[ConversationalBackgroundTasks] Error executing background tasks: {str(e)}")
