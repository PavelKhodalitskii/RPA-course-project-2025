from typing import List, Dict, Optional
from bitrix import Bitrix24API
from bitrix.models import DealModel


class Deal(Bitrix24API):
    base_method_path = "crm.deal"

    def list(self, filters: Dict = None, select: List[str] = None, order: Dict = None, start: int = 0) -> List[Dict]:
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

        return self.callMethod("list", params)

    def add(self, fields: Dict) -> Optional[int]:
        result = self.callMethod("add", {'fields': fields})
        return result if result else None

    def get(self, deal_id: int) -> Optional[Dict]:
        return self.callMethod("get", {'id': deal_id})

    def update(self, deal_id: int, fields: Dict) -> bool:
        result = self.callMethod("update", {'id': deal_id, 'fields': fields})
        return result is not None

    def delete(self, deal_id: int) -> bool:
        result = self.callMethod("delete", {'id': deal_id})
        return result is not None

    def fields(self) -> Dict:
        return self.callMethod("fields")

    def stages(self) -> Dict:
        return self.callMethod("category.stage.list")