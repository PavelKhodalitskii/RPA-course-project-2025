from bitrix24 import Bitrix24
from typing import Dict, Any


class Bitrix24API:
    base_method_path = ""

    def __init__(self, webhook: str):
        self._webhook = webhook
        self._bx24 = Bitrix24(webhook)

    async def callMethod(self, method: str, params: Dict = None) -> Any:
        """Базовый метод для вызова API"""
        full_method = f"{self.base_method_path}.{method}" if self.base_method_path else method
        try:
            if params:
                return await self._bx24.callMethod(full_method, params)
            else:
                return await self._bx24.callMethod(full_method)
        except Exception as e:
            print(f"Ошибка при вызове {full_method}: {e}")
            return None