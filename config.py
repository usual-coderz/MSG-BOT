import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    API_ID = int(os.getenv("API_ID", 0))
    API_HASH = os.getenv("API_HASH")
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    DB_NAME = os.getenv("DB_NAME", "kurigram_poster_bot")

TARGET_CHANNEL_ID = "@mrkter"

    FORCE_SUB_IDS = os.getenv("FORCE_SUB_IDS", "").split()
    FORCE_SUB_LINKS = os.getenv("FORCE_SUB_LINKS", "").split()

    ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split() if x.strip()]

    TARGET_CHANNEL_ID = int(os.getenv("TARGET_CHANNEL_ID", 0))

    POSTER_WELCOME = os.getenv("POSTER_WELCOME")
    POSTER_INFO = os.getenv("POSTER_INFO")
    POSTER_SUCCESS = os.getenv("POSTER_SUCCESS")

    COOLDOWN_SECONDS = 20 * 60
    MAX_POSTS_PER_DAY = 4
    REFERRALS_REQUIRED = 2