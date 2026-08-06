import asyncio
from typing import List, Dict, Any, Optional, Tuple
from groq import AsyncGroq
from Utils.config import settings
from services.gemini_service import GeminiService

class LLMService:
    """
    Unified LLM service using Groq as primary provider and Gemini as secondary fallback.
    Returns (response_text, provider_used) for calls.
    """
    @staticmethod
    def _get_groq_client() -> Optional[AsyncGroq]:
        api_key = settings.GROQ_API_KEY.strip() if settings.GROQ_API_KEY else ""
        if api_key and api_key != "your_groq_api_key_here":
            return AsyncGroq(api_key=api_key)
        return None

    @staticmethod
    async def generate_answer(
        system_instruction: str,
        history: List[Dict[str, Any]],
        current_question: str
    ) -> Tuple[str, str]:
        """
        Generates an answer using Groq (openai/gpt-oss-120b or configured model), falling back to Gemini.
        Returns Tuple[answer_text, provider_used] where provider_used is 'groq' or 'gemini'.
        """
        client = LLMService._get_groq_client()
        if client:
            try:
                messages = [{"role": "system", "content": system_instruction}]
                for msg in history:
                    role = "user" if msg.get("role") == "user" else "assistant"
                    messages.append({"role": role, "content": msg.get("message", "")})
                messages.append({"role": "user", "content": current_question})

                completion = await client.chat.completions.create(
                    model=settings.GROQ_MODEL,
                    messages=messages,
                    max_tokens=1200,
                    temperature=0.7
                )
                answer = completion.choices[0].message.content or ""
                return answer, "groq"
            except Exception as e:
                print(f"[LLMService] Groq API call failed, falling back to Gemini. Error: {str(e)}")

        # Fallback to Gemini
        gemini_answer = await GeminiService.generate_answer(system_instruction, history, current_question)
        return gemini_answer, "gemini"

    @staticmethod
    async def generate_title(first_user_msg: str) -> Tuple[str, str]:
        system_instruction = (
            "You are a helpful assistant. Generate an extremely short, 2 to 4 words title summarizing the user query. "
            "Do not use quotation marks, markdown, prefixing, punctuation, or extra words. Output only the title."
        )
        try:
            res, provider = await LLMService.generate_answer(system_instruction, [], first_user_msg)
            clean_title = res.replace('"', '').replace("'", "").strip()[:140]
            return clean_title or "Admissions Chat", provider
        except Exception:
            return "Admissions Chat", "fallback"

    @staticmethod
    async def generate_summary(existing_summary: Optional[str], new_messages: List[Dict[str, Any]]) -> Tuple[str, str]:
        msg_text = "\n".join([f"{m['role']}: {m['message']}" for m in new_messages])
        prompt = f"Existing Summary: {existing_summary or 'None'}\n\nNew Messages:\n{msg_text}\n\nUpdate the summary of the conversation in a single, short, concise sentence."
        system_instruction = "You are a summarizing assistant. Update the chat summary to keep it short and precise (under 40 words)."
        try:
            res, provider = await LLMService.generate_answer(system_instruction, [], prompt)
            return res.strip(), provider
        except Exception:
            return existing_summary or "Brief summary of chat.", "fallback"

    @staticmethod
    async def extract_insights(transcript: List[Dict[str, Any]]) -> Dict[str, Any]:
        import json
        default_insights = {
            "interested_course": None,
            "budget": None,
            "hostel_requirement": None,
            "scholarship_interest": None,
            "marks": None,
            "city": None,
            "preferred_language": None,
            "lead_score": 0,
            "sentiment": "Neutral",
            "intent": None,
            "last_topic": None
        }
        msg_text = "\n".join([f"{m['role']}: {m['message']}" for m in transcript])
        prompt = (
            "Analyze this chat transcript and extract key CRM metadata. Output a JSON object with the following fields and types:\n"
            "- interested_course (string or null): course the student is inquiring about\n"
            "- budget (string or null): financial details, budget limits or payment capability discussed\n"
            "- hostel_requirement (boolean or null): true if they asked about hostel/dorm facilities, false if they indicated they don't need it, null otherwise\n"
            "- scholarship_interest (boolean or null): true if they asked about scholarships or financial aid, null otherwise\n"
            "- marks (string or null): any academic scores, GPAs, or percentages mentioned\n"
            "- city (string or null): user's home location, location or state mentioned\n"
            "- preferred_language (string or null): primary language discussed or requested\n"
            "- lead_score (integer 0-100): score based on depth of inquiries (admissions/eligibility is high, e.g. 70-90, basic greeting is low, e.g. 5-15)\n"
            "- sentiment (string): one of 'Positive', 'Neutral', 'Negative'\n"
            "- intent (string or null): main intent (e.g. 'Admissions', 'Scholarships', 'Hostel', 'Placements')\n"
            "- last_topic (string or null): specific subtopic last discussed\n\n"
            f"Transcript:\n{msg_text}\n\n"
            "Return ONLY a valid JSON object. No extra explanations, no markdown, no ```json formatting."
        )
        system_instruction = "You are a structured CRM metadata extractor. Output only raw JSON."
        try:
            res_text, _ = await LLMService.generate_answer(system_instruction, [], prompt)
            res_text = res_text.strip().replace("```json", "").replace("```", "").strip()
            extracted = json.loads(res_text)
            for k in default_insights:
                if k not in extracted:
                    extracted[k] = default_insights[k]
            return extracted
        except Exception as e:
            print(f"[LLMService] Insights extraction failed: {str(e)}")
            return default_insights
