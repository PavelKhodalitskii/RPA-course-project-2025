from pathlib import Path

from config import config


def get_base_path():
    return Path(config.BASE_PATH)

def get_cdirectory():
    return Path(config.BASE_PATH) / config.C_DIR

