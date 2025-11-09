from typing import Dict, List, Optional

from bitrix import Bitrix24API


class Company(Bitrix24API):
    base_method_path = "crm.company"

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

    async def get(self, company_id: int) -> Optional[Dict]:
        return await self.callMethod("get", {'id': company_id})

    async def update(self, company_id: int, fields: Dict) -> bool:
        result = await self.callMethod("update", {'id': company_id, 'fields': fields})
        return result is not None

    async def delete(self, company_id: int) -> bool:
        result = await self.callMethod("delete", {'id': company_id})
        return result is not None

    async def fields(self) -> Dict:
        return await self.callMethod("fields")
