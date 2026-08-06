from typing import Dict, Any

class LocalIntentRouter:
    # Keyword list for each intent classification
    INTENT_KEYWORDS = {
        "admissions": [
            "admission", "apply", "enroll", "join", "eligibility", 
            "criteria", "registration", "intake", "process", "deadline"
        ],
        "fees": [
            "fee", "pay", "cost", "tuition", "charge", 
            "payment", "due", "instalment", "structure"
        ],
        "scholarships": [
            "scholarship", "financial aid", "grant", "stipend", 
            "concession", "waiver", "tier", "financial support"
        ],
        "placements": [
            "placement", "job", "salary", "package", "recruit", 
            "company", "companies", "placement cell", "hiring", "recruitment"
        ],
        "attendance": [
            "attendance", "present", "absent", "leave", "od", 
            "on duty", "medical certificate", "shortage"
        ],
        "hostel": [
            "hostel", "room", "accommodation", "warden", 
            "mess", "dorm", "boarding", "stay"
        ],
        "transport": [
            "transport", "bus", "route", "pickup", 
            "vehicle", "driver", "stops", "conveyance"
        ],
        "academics": [
            "course", "syllabus", "exam", "academic", "cgpa", 
            "curriculum", "subject", "credits", "semester", "grade", "gpa"
        ],
        "faculty": [
            "faculty", "teacher", "professor", "principal", 
            "hod", "staff", "instructor", "lecturer", "dean"
        ],
        "facilities": [
            "library", "lab", "canteen", "facility", 
            "facilities", "ground", "gym", "wifi", "internet", "campus"
        ],
        "grievance": [
            "complaint", "grievance", "report", "harass", 
            "issue", "support", "ragging", "helpline", "dispute"
        ],
        "general_faq": [
            "hi", "hello", "hey", "good morning", "good afternoon", "good evening",
            "thank you", "thanks", "how are you", "greetings", "riddle", "joke",
            "who are you", "what can you do", "help me", "can you help"
        ]
    }

    @classmethod
    def classify_intent(cls, message: str) -> Dict[str, Any]:
        """
        Classifies the intent of the message locally using keyword matching.
        No Gemini calls allowed.
        """
        msg = message.lower().strip()
        
        best_intent = "unknown"
        max_matches = 0

        # Count keyword occurrences for each intent
        for intent, keywords in cls.INTENT_KEYWORDS.items():
            matches = 0
            for kw in keywords:
                # Use word boundaries or simple substring check
                if kw in msg:
                    matches += 1
            if matches > max_matches:
                max_matches = matches
                best_intent = intent

        # Determine confidence score based on match count
        if max_matches > 0:
            confidence = min(0.5 + (max_matches * 0.1), 0.95)
        else:
            confidence = 0.5
            best_intent = "unknown"

        return {
            "intent": best_intent,
            "confidence": confidence
        }
