from typing import List

import pandas as pd

from bitrix.models import DealModel


class Deals:
    @classmethod
    def from_bitrix(cls, deals_list: List[DealModel]):
        deals_list = [deal.model_dump_flat() for deal in deals_list]
        obj = cls()
        obj._data = pd.DataFrame(deals_list) 
        return obj
    
    @property
    def data(self):
        return self._data