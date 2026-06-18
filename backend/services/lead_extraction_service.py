import re
from typing import Dict, Optional

class LeadExtractionService:
    @staticmethod
    def extract_details(text: str) -> Dict[str, Optional[str]]:
        # Normalize spaces
        normalized_text = re.sub(r'\s+', ' ', text).strip()
        
        email = None
        phone = None
        name = None
        interested_course = None
        city = None

        # 1. Email extraction (using the regex format: [\w.-]+@[\w.-]+\.\w+)
        email_match = re.search(r'([\w\.\-]+@[\w\.\-]+\.\w+)', normalized_text, re.IGNORECASE)
        if email_match:
            email = email_match.group(1)

        # 2. Phone extraction (10-digit Indian mobile number starting with 6-9)
        # Handle optional +91, 91, or 0 prefix
        phone_match = re.search(r'\b(?:(?:\+|0{0,2})91[\s-]?)?([6-9]\d{9})\b', normalized_text)
        if phone_match:
            phone = phone_match.group(1)
        else:
            # Fallback to any 10 consecutive digits
            fallback_match = re.search(r'\b(\d{10})\b', normalized_text)
            if fallback_match:
                phone = fallback_match.group(1)

        # 3. Name extraction using regex
        name_patterns = [
            r'\bmy name is\s+([A-Za-z]+(?:\s+[A-Za-z]+){0,2})\b',
            r'\bname:\s*([A-Za-z]+(?:\s+[A-Za-z]+){0,2})\b',
            r'\bi\'m\s+([A-Za-z]+(?:\s+[A-Za-z]+){0,2})\b',
            r'\bi am\s+([A-Za-z]+(?:\s+[A-Za-z]+){0,2})\b',
            r'\bname is\s+([A-Za-z]+(?:\s+[A-Za-z]+){0,2})\b'
        ]
        
        ignored_words = {
            "interested", "joining", "enroll", "applying", "apply", 
            "admissions", "admission", "fees", "how", "what", "where", 
            "student", "help", "please", "contact", "want", "like"
        }
        for pattern in name_patterns:
            match = re.search(pattern, normalized_text, re.IGNORECASE)
            if match:
                parsed_name = match.group(1).strip()
                if not any(w in parsed_name.lower() for w in ignored_words):
                    name = parsed_name
                    break

        # 4. Course extraction using regex
        course_patterns = [
            r'\binterested in\s+([A-Za-z0-9\s\+\#\-]+?)(?:\.|$|my|email|phone|city|contact)',
            r'\bcourse:\s*([A-Za-z0-9\s\+\#\-]+?)(?:\.|$|my|email|phone|city|contact)',
            r'\bprogram:\s*([A-Za-z0-9\s\+\#\-]+?)(?:\.|$|my|email|phone|city|contact)',
            r'\bjoining\s+([A-Za-z0-9\s\+\#\-]+?)(?:\.|$|my|email|phone|city|contact)'
        ]
        for pattern in course_patterns:
            match = re.search(pattern, normalized_text, re.IGNORECASE)
            if match:
                parsed_course = match.group(1).strip()
                if parsed_course.lower() not in ["next year", "joining", "now"]:
                    interested_course = parsed_course
                    break

        # 5. City extraction using regex
        city_patterns = [
            r'\bcity:\s*([A-Za-z\s]+?)(?:\.|$|my|email|phone|interested|course)',
            r'\blocation:\s*([A-Za-z\s]+?)(?:\.|$|my|email|phone|interested|course)',
            r'\bfrom\s+([A-Za-z\s]+?)(?:\.|$|my|email|phone|interested|course)',
            r'\bliving in\s+([A-Za-z\s]+?)(?:\.|$|my|email|phone|interested|course)'
        ]
        for pattern in city_patterns:
            match = re.search(pattern, normalized_text, re.IGNORECASE)
            if match:
                parsed_city = match.group(1).strip()
                if parsed_city.lower() not in ["admission", "admissions", "gmail", "com", "phone", "email", "interested"]:
                    city = parsed_city
                    break

        return {
            "name": name,
            "email": email,
            "phone": phone,
            "interested_course": interested_course,
            "city": city
        }
