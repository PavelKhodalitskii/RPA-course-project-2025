from typing import Dict, List, Optional

from bitrix import Bitrix24API


class Company(Bitrix24API):
    base_method_path = "crm.company"

    def list(self, filters: Dict = None, select: List[str] = None, order: Dict = None, start: int = 0) -> List[Dict]:
        params = {}
        if filters:
            params['filter'] = filters
        if select:
            params['select'] = select
        if order:
            params['order'] = order
        if start > 0:
            params['start'] = start
        
        return self.callMethod("list", params)

    def add(self, fields: Dict) -> Optional[int]:
        result = self.callMethod("add", {'fields': fields})
        return result if result else None

    def get(self, company_id: int) -> Optional[Dict]:
        return self.callMethod("get", {'id': company_id})

    def update(self, company_id: int, fields: Dict) -> bool:
        result = self.callMethod("update", {'id': company_id, 'fields': fields})
        return result is not None

    def delete(self, company_id: int) -> bool:
        result = self.callMethod("delete", {'id': company_id})
        return result is not None

    def fields(self) -> Dict:
        return self.callMethod("fields")
