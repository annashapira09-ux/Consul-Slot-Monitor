import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", "15"))

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is not set in .env")

SUBSCRIBERS_FILE = "subscribers.json"
