import json
import google.generativeai as genai
from Utils.config import settings
from typing import Dict, Any

class IntentRouterService:
    _configured = False

    @classmethod
    def _configure(cls):
        if not cls._configured:
            api_key = settings.GEMINI_API_KEY
            if api_key and api_key != "your_gemini_api_key_here":
                genai.configure(api_key=api_key)
                cls._configured = True

    @classmethod
    async def classify_intent(cls, message: str) -> Dict[str, Any]:
        """
        Classifies the intent of the user message.
        Supported intents:
        - admissions
        - fees
        - scholarships
        - placements
        - attendance
        - hostel
        - transport
        - academics
        - faculty
        - facilities
        - grievance
        - general_faq
        - unknown
        
        Returns:
            Dict containing "intent" and "confidence".
        """
        api_key = settings.GEMINI_API_KEY
        if not api_key or api_key == "your_gemini_api_key_here":
            return cls._rule_based_fallback(message)

        cls._configure()

        prompt = f"""
You are an intent classification system for a college chatbot.
Analyze the user query and classify it into exactly ONE of the following 13 supported intents:
1. admissions (questions about admission criteria, process, deadlines, applications)
2. fees (questions about tuition, exam fees, miscellaneous costs, payment methods)
3. scholarships (questions about financial aid, scholarship eligibility, awards)
4. placements (questions about job placements, package, companies, recruitment drive)
5. attendance (questions about attendance policies, rules, requirements, leave)
6. hostel (questions about hostel accommodation, rooms, hostel fees, mess)
7. transport (questions about bus routes, timing, transport fees, college vehicles)
8. academics (questions about courses, syllabus, exams, curriculum, grading)
9. faculty (questions about professors, teachers, HODs, staff details)
10. facilities (questions about library, labs, sports, campus, canteen)
11. grievance (questions about complaints, support desk, reporting issues)
12. general_faq (general greetings, small talk, general questions not covered above)
13. unknown (completely irrelevant questions, spam, or gibberish)

Return ONLY a JSON object in this format:
{{
  "intent": "intent_name",
  "confidence": float (between 0.0 and 1.0)
}}

User query: "{message}"
"""
        import asyncio
        loop = asyncio.get_event_loop()

        def _call_gemini():
            model = genai.GenerativeModel("gemini-2.5-flash-lite")
            response = model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            return response.text

        try:
            res_text = await loop.run_in_executor(None, _call_gemini)
            data = json.loads(res_text.strip())
            intent = data.get("intent", "unknown")
            confidence = float(data.get("confidence", 0.0))
            
            valid_intents = {
                "admissions", "fees", "scholarships", "placements", "attendance",
                "hostel", "transport", "academics", "faculty", "facilities",
                "grievance", "general_faq", "unknown"
            }
            if intent not in valid_intents:
                intent = "unknown"
                confidence = 0.0
            return {"intent": intent, "confidence": confidence}
        except Exception as e:
            print(f"[IntentRouterService] LLM intent classification failed: {str(e)}")
            return cls._rule_based_fallback(message)

    @classmethod
    def _rule_based_fallback(cls, message: str) -> Dict[str, Any]:
        msg = message.lower().strip()
        
        # Exact/keyword match routing fallback
        if "admission" in msg or "apply" in msg or "enroll" in msg or "join" in msg:
            return {"intent": "admissions", "confidence": 0.90}
        elif "fee" in msg or "pay" in msg or "cost" in msg or "tuition" in msg or "charge" in msg:
            return {"intent": "fees", "confidence": 0.90}
        elif "scholarship" in msg or "financial aid" in msg or "grant" in msg:
            return {"intent": "scholarships", "confidence": 0.90}
        elif "placement" in msg or "job" in msg or "salary" in msg or "package" in msg or "recruit" in msg or "placement cell" in msg:
            return {"intent": "placements", "confidence": 0.90}
        elif "attendance" in msg or "present" in msg or "absent" in msg or "leave" in msg or "od " in msg or "on duty" in msg:
            return {"intent": "attendance", "confidence": 0.90}
        elif "hostel" in msg or "room" in msg or "mess" in msg or "dorm" in msg or "warden" in msg:
            return {"intent": "hostel", "confidence": 0.90}
        elif "transport" in msg or "bus" in msg or "route" in msg or "pickup" in msg or "vehicle" in msg:
            return {"intent": "transport", "confidence": 0.90}
        elif "course" in msg or "syllabus" in msg or "exam" in msg or "academic" in msg or "cgpa" in msg or "curriculum" in msg or "subject" in msg:
            return {"intent": "academics", "confidence": 0.90}
        elif "faculty" in msg or "teacher" in msg or "professor" in msg or "principal" in msg or "hod" in msg or "staff" in msg or "instructor" in msg:
            return {"intent": "faculty", "confidence": 0.90}
        elif "library" in msg or "lab" in msg or "canteen" in msg or "facility" in msg or "facilities" in msg or "ground" in msg or "gym" in msg:
            return {"intent": "facilities", "confidence": 0.90}
        elif "complaint" in msg or "grievance" in msg or "report" in msg or "harass" in msg or "issue" in msg or "support" in msg:
            return {"intent": "grievance", "confidence": 0.90}
        elif any(greeting in msg for greeting in ["hi", "hello", "hey", "good morning", "good afternoon", "thank you", "thanks"]):
            return {"intent": "general_faq", "confidence": 0.85}
        
        return {"intent": "unknown", "confidence": 0.50}
