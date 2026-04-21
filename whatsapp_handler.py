# whatsapp_handler.py
"""
WhatsApp integration via Twilio API.
Twilio has a free sandbox for testing WhatsApp.
Sign up at: https://www.twilio.com/try-twilio
"""
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_NUMBER


def send_whatsapp_message(to_number: str, message: str) -> dict:
    """
    Send a WhatsApp message via Twilio.
    
    Args:
        to_number: Recipient's WhatsApp number (e.g., "whatsapp:+923001234567")
        message: Text to send
    
    Returns:
        dict with status and message SID
    """
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
        return {
            "status": "error",
            "message": "Twilio credentials not configured in .env file"
        }

    try:
        from twilio.rest import Client
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

        # Ensure number has whatsapp: prefix
        if not to_number.startswith("whatsapp:"):
            to_number = f"whatsapp:{to_number}"

        msg = client.messages.create(
            from_=TWILIO_WHATSAPP_NUMBER,
            body=message,
            to=to_number
        )

        return {
            "status": "success",
            "sid": msg.sid,
            "to": to_number
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


def format_bot_response_for_whatsapp(bot_response: str, escalate: bool = False) -> str:
    """Format the bot response nicely for WhatsApp."""
    if escalate:
        return (
            f"🤖 *Autoserve Bot*\n\n"
            f"{bot_response}\n\n"
            f"━━━━━━━━━━━━━━\n"
            f"⚠️ *This query has been flagged for human review.*\n"
            f"A support agent will contact you shortly."
        )
    return f"🤖 *Autoserve Bot*\n\n{bot_response}"