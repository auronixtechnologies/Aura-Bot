import abc

class BaseNotificationService(abc.ABC):
    """
    Abstract Base Class for Notification Services (Email, WhatsApp, SMS).
    Subclasses will implement specific provider integrations (e.g. SendGrid, Twilio).
    """
    @abc.abstractmethod
    async def send_email(self, to_email: str, subject: str, body: str) -> bool:
        """Sends email to the recipient."""
        pass

    @abc.abstractmethod
    async def send_whatsapp(self, to_number: str, message: str) -> bool:
        """Sends a WhatsApp message to the recipient."""
        pass

    @abc.abstractmethod
    async def send_sms(self, to_number: str, message: str) -> bool:
        """Sends an SMS to the recipient."""
        pass

class MockNotificationService(BaseNotificationService):
    """
    Mock implementation of NotificationService for local testing and architectural readiness.
    Only logs output to console.
    """
    async def send_email(self, to_email: str, subject: str, body: str) -> bool:
        print(f"[NotificationService] MOCK Email sent to: {to_email} | Subject: {subject} | Body snippet: {body[:60]}...")
        return True

    async def send_whatsapp(self, to_number: str, message: str) -> bool:
        print(f"[NotificationService] MOCK WhatsApp message sent to: {to_number} | Message snippet: {message[:60]}...")
        return True

    async def send_sms(self, to_number: str, message: str) -> bool:
        print(f"[NotificationService] MOCK SMS sent to: {to_number} | Message snippet: {message[:60]}...")
        return True

# Export a single global instance for service usage
notification_service = MockNotificationService()
