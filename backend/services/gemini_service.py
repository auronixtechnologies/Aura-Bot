import asyncio
import httpx
import google.generativeai as genai
from Utils.config import settings
from typing import List, Dict, Any, Optional

class GeminiService:
    @staticmethod
    def _configure():
        api_key = settings.GEMINI_API_KEY
        if api_key and api_key != "your_gemini_api_key_here":
            genai.configure(api_key=api_key)

    @staticmethod
    async def generate_answer(
        system_instruction: str,
        history: List[Dict[str, Any]],
        current_question: str
    ) -> str:
        api_key = settings.GEMINI_API_KEY
        if not api_key or api_key == "your_gemini_api_key_here":
            return "This is a mock answer because GEMINI_API_KEY is not configured."
            
        GeminiService._configure()
        
        contents = []
        for msg in history:
            role = "user" if msg["role"] == "user" else "model"
            contents.append({
                "role": role,
                "parts": [{"text": msg["message"]}]
            })
        
        contents.append({
            "role": "user",
            "parts": [{"text": current_question}]
        })
        
        loop = asyncio.get_event_loop()
        
        def _call_generate():
            model = genai.GenerativeModel(
                model_name="gemini-2.5-flash-lite",
                system_instruction=system_instruction,
                generation_config=genai.GenerationConfig(max_output_tokens=1200)
            )
            response = model.generate_content(contents)
            return response.text
            
        try:
            return await loop.run_in_executor(None, _call_generate)
        except Exception as e:
            print(f"[GeminiService] SDK generation failed, trying HTTP fallback... Error: {str(e)}")
            # Fallback to direct HTTP request
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
            payload = {
                "contents": contents,
                "systemInstruction": {
                    "parts": [{"text": system_instruction}]
                },
                "generationConfig": {
                    "maxOutputTokens": 1200
                }
            }
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, timeout=30.0)
                response.raise_for_status()
                data = response.json()
                return data["candidates"][0]["content"]["parts"][0]["text"]

    @staticmethod
    async def generate_title(first_user_msg: str) -> str:
        api_key = settings.GEMINI_API_KEY
        if not api_key or api_key == "your_gemini_api_key_here":
            return "Admissions Chat"
            
        system_instruction = (
            "You are a helpful assistant. Generate a extremely short, 2 to 4 words title summarizing the user query. "
            "Do not use quotation marks, markdown, prefixing, punctuation, or extra words. Output only the title."
        )
        history = []
        try:
            res = await GeminiService.generate_answer(system_instruction, history, first_user_msg)
            return res.replace('"', '').replace("'", "").strip()[:140]
        except Exception:
            return "Admissions Chat"

    @staticmethod
    async def generate_summary(existing_summary: Optional[str], new_messages: List[Dict[str, Any]]) -> str:
        api_key = settings.GEMINI_API_KEY
        if not api_key or api_key == "your_gemini_api_key_here":
            return "Brief summary of chat."

        msg_text = "\n".join([f"{m['role']}: {m['message']}" for m in new_messages])
        prompt = f"Existing Summary: {existing_summary or 'None'}\n\nNew Messages:\n{msg_text}\n\nUpdate the summary of the conversation in a single, short, concise sentence."
        system_instruction = "You are a summarizing assistant. Update the chat summary to keep it short and precise (under 40 words)."
        try:
            return await GeminiService.generate_answer(system_instruction, [], prompt)
        except Exception:
            return existing_summary or "Brief summary of chat."

    @staticmethod
    async def extract_insights(transcript: List[Dict[str, Any]]) -> Dict[str, Any]:
        import json
        api_key = settings.GEMINI_API_KEY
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
        if not api_key or api_key == "your_gemini_api_key_here":
            return default_insights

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
            res_text = await GeminiService.generate_answer(system_instruction, [], prompt)
            # Remove potential markdown block wraps
            res_text = res_text.strip().replace("```json", "").replace("```", "").strip()
            extracted = json.loads(res_text)
            # Ensure types align
            for k in default_insights:
                if k not in extracted:
                    extracted[k] = default_insights[k]
            return extracted
        except Exception as e:
            print(f"[GeminiService] Insights extraction failed: {str(e)}")
            return default_insights

