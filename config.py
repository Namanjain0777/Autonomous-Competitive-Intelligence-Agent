from dotenv import load_dotenv
import os

load_dotenv()

GOOGLE_API_KEY      = os.getenv("GOOGLE_API_KEY")
UPSTASH_REDIS_URL   = os.getenv("UPSTASH_REDIS_URL")
UPSTASH_REDIS_TOKEN = os.getenv("UPSTASH_REDIS_TOKEN")
RESEND_API_KEY      = os.getenv("RESEND_API_KEY")
RECIPIENT_EMAIL     = os.getenv("RECIPIENT_EMAIL")
SLACK_WEBHOOK_URL   = os.getenv("SLACK_WEBHOOK_URL", "")
SQLITE_PATH         = "intel.db"
SCHEDULE_HOUR       = 7

COMPETITORS = [
    {
        "name": "OpenAI",
        "urls": [
            "https://openai.com/pricing",
            "https://openai.com/blog"
        ]
    },
    {
        "name": "Mistral",
        "urls": [
            "https://mistral.ai/news",
        ]
    },
]