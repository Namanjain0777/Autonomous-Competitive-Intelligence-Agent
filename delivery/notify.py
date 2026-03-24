import resend
import httpx
import os
from config import RESEND_API_KEY, SLACK_WEBHOOK_URL, RECIPIENT_EMAIL

resend.api_key = RESEND_API_KEY


def send_email(briefing: str):
    try:
        resend.Emails.send({
            "from":    "Intel Agent <onboarding@resend.dev>",
            "to":      [RECIPIENT_EMAIL],
            "subject": f"Daily Competitive Briefing",
            "text":    briefing,
        })
        print("Email sent successfully.")
    except Exception as e:
        print(f"Email failed: {e}")


def send_slack(briefing: str):
    if not SLACK_WEBHOOK_URL:
        return
    try:
        httpx.post(
            SLACK_WEBHOOK_URL,
            json={"text": f"*Daily Intel Briefing*\n\n{briefing[:2000]}"},
            timeout=10
        )
        print("Slack message sent.")
    except Exception as e:
        print(f"Slack failed: {e}")