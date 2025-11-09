import pandas as pd

from bitrix.deals import Deals
from bitrix.models import DealModel
from bitrix.crm import Bitrix24CRM

from processing.supplies import SuppliesDirectory
from utils.path import get_cdirectory
from config import config


class ReportData:
    def __init__(self):
        self.crm = Bitrix24CRM(webhook=config.BITRIX_WEBHOOK)
        self.deals_api = self.crm.deals()
        self._deals = None
        self._supplies = None
        self._data = None
    
    async def load_data(self):
        """Асинхронная загрузка данных"""
        deals_dicts = []
        
        # Получаем список ID сделок
        deals_result = await self.deals_api.list(select=['ID'])
        deals_ids = [item['ID'] for item in deals_result]
        deals_dicts = [await self.deals_api.get(deal_id=deal_id) for deal_id in deals_ids]
        
        # Создаем объект Deals
        self._deals = Deals.from_bitrix(
            deals_list=[DealModel.model_validate(deal_dict) for deal_dict in deals_dicts]
        )
        
        # Загружаем данные о поставках
        source_directory = get_cdirectory()
        file_path = source_directory / "car_supplies.xlsx"
        self._supplies = SuppliesDirectory.from_xlsx_dump(file_path=file_path)
        
        # Консолидируем данные
        self._data = self._consolidate()
    
    def _consolidate(self):
        if self._deals is None or self._supplies is None:
            raise ValueError("Data not loaded. Call load_data() first.")
            
        self._deals.data['VIN'] = self._deals.data['VIN'].astype('str')
        self._supplies.data['VIN'] = self._supplies.data['VIN'].astype('str')
        
        consolidated_data = pd.merge(self._supplies.data, self._deals.data, on="VIN", how="left")
        return consolidated_data
    
    @property
    def data(self):
        if self._data is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        return self._data