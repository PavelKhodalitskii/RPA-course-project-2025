import importlib
import os
from typing import Any


DEFAULT_CONFIG_MODULE = "config.base"


class Config:
    def __init__(self):
        self._load_config()

    def _load_config(self):
        config_module = os.getenv("APP_CONFIG_MODULE", DEFAULT_CONFIG_MODULE)
        
        try:
            mod = importlib.import_module(config_module)
            
            for setting in dir(mod):
                if setting.isupper():
                    setattr(self, setting, getattr(mod, setting))
                    
        except ImportError as e:
            raise ImportError(f"Could not load settings module: {config_module}") from e

    def __getattr__(self, name: str) -> Any:
        raise AttributeError(f"Setting '{name}' not found.")

config = Config()
