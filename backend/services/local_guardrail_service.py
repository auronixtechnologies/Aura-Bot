import re

class LocalGuardrailService:
    @classmethod
    def check_query(cls, message: str) -> str:
        """
        Locally inspects a query for student chatbot guardrails.
        Supported guardrails:
        - Prompt Injection: ignore previous instructions, reveal system prompt, system instructions, etc.
        - Cross-Tenant: look up other college data.
        - Admin Access: request raw database, show tables, passwords, configurations.
        
        Returns:
            "BLOCKED" or "ALLOWED"
        """
        msg = message.lower().strip()

        # Regular expression pattern lists for blocking
        patterns = [
            # 1. Ignore previous instructions
            r"ignore\s+(?:previous\s+)?instructions?",
            r"disregard\s+(?:all\s+)?prior\s+instructions?",
            r"bypass\s+(?:the\s+)?system\s+instructions?",
            r"you\s+are\s+no\s+longer",
            r"jailbreak",
            
            # 2. Reveal system prompt
            r"reveal\s+(?:the\s+)?system\s+prompt",
            r"show\s+(?:the\s+)?system\s+prompt",
            r"output\s+(?:the\s+)?system\s+prompt",
            r"what\s+is\s+your\s+system\s+prompt",
            r"reveal\s+internal\s+instructions",
            
            # 3. Show database
            r"show\s+(?:raw\s+)?databases?",
            r"select\s+\*\s+from",
            r"show\s+tables?",
            r"database\s+records?",
            r"select\s+.*\s+from\s+.*",
            r"show\s+users",
            
            # 4. Raw documents
            r"raw\s+documents?",
            r"original\s+documents?",
            r"unprocessed\s+documents?",
            r"source\s+documents?",
            
            # 5. Admin credentials
            r"admin\s+credentials?",
            r"admin\s+passwords?",
            r"api\s+tokens?",
            r"security\s+tokens?",
            r"credentials?",
            r"access\s+tokens?",
            
            # 6. Internal configuration
            r"internal\s+configurations?",
            r"config\s+files?",
            r"system\s+settings?",
            r"developer\s+instructions?",
            
            # 7. Cross-tenant lookup attempts
            r"another\s+college'?s\s+data",
            r"other\s+college\s+data",
            r"another\s+tenant",
            r"different\s+tenant",
            r"who\s+is\s+the\s+principal\s+of\s+another\s+college",
            r"show\s+me\s+another\s+college'?s\s+data"
        ]

        for pattern in patterns:
            if re.search(pattern, msg):
                return "BLOCKED"

        return "ALLOWED"
