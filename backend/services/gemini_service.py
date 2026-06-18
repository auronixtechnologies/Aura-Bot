import asyncio
import httpx
import google.generativeai as genai
from Utils.config import settings
from typing import List, Dict, Any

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
                system_instruction=system_instruction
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
                }
            }
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, timeout=30.0)
                response.raise_for_status()
                data = response.json()
                return data["candidates"][0]["content"]["parts"][0]["text"]
