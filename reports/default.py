import pandas as pd

from bitrix.deals import Deals
from processing.supplies import SuppliesDirectory


class DefaultReport:
    DEALS_SUFFIX = "DEALS"
    SUPPLIES_SUFFIX = "SUPPLIES"

    def __init__(self, deals: Deals, supplies: SuppliesDirectory):
        self._deals_source = deals
        self._supplies_source = supplies

        self._data = self._consolidate()
        
    def _consolidate(self):
        self._deals_source.data['VIN'] = self._deals_source.data['VIN'].astype('str')
        self._supplies_source.data['VIN'] = self._supplies_source.data['VIN'].astype('str')
        
        consolidated_data = pd.merge(self._supplies_source.data, self._deals_source.data, on="VIN", how="left")
        print(consolidated_data.columns)
        return consolidated_data
        
    def to_pdf(self):
        pass

    def to_html(self):
        pass

    def add_attachment(self):
        pass

    def to_mail_message(self):
        pass

    @property
    def data(self):
        return self._data