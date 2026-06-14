import os
from dotenv import load_dotenv

load_dotenv()


LRCLIB_BASE_URL = "https://lrclib.net/api"

DISCORD_CLIENT_ID = os.getenv("DISCORD_CLIENT_ID", "1515531083704303767")
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "")

POLL_INTERVAL = float(os.getenv("POLL_INTERVAL", "0.5"))
STATUS_NO_SONG = "Nothing playing"
STATUS_PAUSED = "Paused"
STATUS_NO_LYRICS = "No lyrics available"
STATUS_MAX_LENGTH = 128
SYNC_OFFSET = float(os.getenv("SYNC_OFFSET", "1.0"))
