from typing import List, Dict, Optional
from bitrix import Bitrix24API


class Contact(Bitrix24API):
    base_method_path = "crm.contact"

    async def list(self, filters: Dict = None, select: List[str] = None, order: Dict = None, start: int = 0) -> List[Dict]:
        params = {}
        if filters:
            params['filter'] = filters
        if select:
            params['select'] = select
        if order:
            params['order'] = order
        if start > 0:
            params['start'] = start
        
        return await self.callMethod("list", params)

    async def add(self, fields: Dict) -> Optional[int]:
        result = await self.callMethod("add", {'fields': fields})
        return result if result else None

    async def get(self, contact_id: int) -> Optional[Dict]:
        return await self.callMethod("get", {'id': contact_id})

    async def update(self, contact_id: int, fields: Dict) -> bool:
        result = await self.callMethod("update", {'id': contact_id, 'fields': fields})
        return result is not None

    async def delete(self, contact_id: int) -> bool:
        result = await self.callMethod("delete", {'id': contact_id})
        return result is not None

    async def fields(self) -> Dict:
        return await self.callMethod("fields")