import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()

BASE_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 1C conntion setup
C_DIR = "data"

# Bitrix connection setup
BITRIX_WEBHOOK = os.getenv("BITRIX_WEBHOOK")

API_PREFIX = "/api"
API_HOST = os.getenv("API_HOST")
API_PORT = os.getenv("API_PORT")

REPORTS_TEMPLATE_DIR = Path(".") / "reports" / "templates"

REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")

MAIL_SENDER = "playground01@mail.ru"
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
IMAP_PASSWORD = os.getenv("IMAP_PASSWORD")