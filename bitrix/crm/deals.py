from typing import List, Dict, Optional
from bitrix import Bitrix24API
from bitrix.models import DealModel


class Deal(Bitrix24API):
    base_method_path = "crm.deal"

    async def list(self, filters: Dict = None, select: List[str] = None, order: Dict = None, start: int = 0) -> List[Dict]:
        params = {}
        if filters:
            params['filter'] = filters
            
        if select:
            params['select'] = select
        else:
            params['select'] = DealModel.model_fields.keys()

        if order:
            params['order'] = order
        if start > 0:
            params['start'] = start

        return await self.callMethod("list", params)

    async def add(self, fields: Dict) -> Optional[int]:
        result = await self.callMethod("add", {'fields': fields})
        return result if result else None

    async def get(self, deal_id: int) -> Optional[Dict]:
        return await self.callMethod("get", {'id': deal_id})

    async def update(self, deal_id: int, fields: Dict) -> bool:
        result = await self.callMethod("update", {'id': deal_id, 'fields': fields})
        return result is not None

    async def delete(self, deal_id: int) -> bool:
        result = await self.callMethod("delete", {'id': deal_id})
        return result is not None

    async def fields(self) -> Dict:
        return await self.callMethod("fields")

    async def stages(self) -> Dict:
        return await self.callMethod("category.stage.list")