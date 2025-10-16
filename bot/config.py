import logging
from pathlib import Path

import environ

env_path = Path(__name__).parent.parent / '.env'
environ.Env.read_env(str(env_path))  # DEV
env = environ.Env()

logging.basicConfig(level=logging.DEBUG)
log = logging.getLogger("main")


BOT_TOKEN = env("TELEGRAM_TOKEN")

API_BASE_URL = env("API_BASE_URL")
API_CLIENT_ID = env("API_CLIENT_ID")
API_CLIENT_SECRET = env("API_CLIENT_SECRET")
