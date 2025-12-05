import os

OWNER_ID = int(os.getenv("OWNER_ID", "8317563450"))
OWNER_USERNAME = "@KIFZLDEV"
OWNER_IDS = [OWNER_ID]

TELEGRAM_API_ID = os.getenv("TELEGRAM_API_ID")
TELEGRAM_API_HASH = os.getenv("TELEGRAM_API_HASH")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", "KIFZL_DEV_BOT_ENCRYPTION_KEY___")

REQUIRED_GROUPS = [
    {
        "name": "Agent Viber",
        "link": os.getenv("GROUP_A_LINK", "https://t.me/agentviber12"),
        "chat_id": None,
        "username": "agentviber12"
    },
    {
        "name": "Channel Viber",
        "link": os.getenv("GROUP_B_LINK", "https://t.me/channelviber"),
        "chat_id": None,
        "username": "channelviber"
    }
]

VIP_DURATION_DAYS = 7
VVIP_DURATION_DAYS = 30

VIP_DAILY_LIMIT = 50
VVIP_DAILY_LIMIT = 100
FREE_DAILY_LIMIT = 10

ROLE_HIERARCHY = {
    "user": 0,
    "vip": 1,
    "vvip": 2,
    "owner": 3
}

DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

BOT_CREATOR = "@KIFZLDEV"
BOT_SUPPORT = "@KIFZLDEV"
BOT_NAME = "KIFZL DEV BOT"

MAX_FILE_SIZE = 15 * 1024 * 1024
RATE_LIMIT_WINDOW = 60
RATE_LIMIT_MAX = 30

VIP_BENEFITS = [
    "Akses semua fitur konversi",
    "Limit harian 50 request",
    "Prioritas support",
    "Akses file tools lengkap"
]

VVIP_BENEFITS = [
    "Semua benefit VIP",
    "Limit harian 100 request",
    "Prioritas tertinggi",
    "Fitur eksklusif",
    "Support 24/7"
]

def is_owner(user_id: int) -> bool:
    return user_id in OWNER_IDS
