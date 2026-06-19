import os
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
OWNER_ID = int(os.getenv("OWNER_ID", "0"))
DATABASE_PATH = os.getenv("DATABASE_PATH", "vanity.db")
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "45"))

EMBED_COLOR = 0x000000
