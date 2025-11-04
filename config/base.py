import os
from dotenv import load_dotenv


load_dotenv()

BASE_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 1C conntion setup
C_DIR = "data"


# Bitrix connection setup
BITRIX_WEBHOOK = os.getenv("BITRIX_WEBHOOK")
