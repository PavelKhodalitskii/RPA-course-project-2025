from typing import Dict, List

from bitrix import Bitrix24API
from bitrix.crm import Company, Contact, Deal


class Bitrix24CRM(Bitrix24API):
    base_method_path = "crm"

    def companies(self) -> 'Company':
        return Company(self._webhook)

    def contacts(self) -> 'Contact':
        return Contact(self._webhook)

    def deals(self) -> 'Deal':
        return Deal(self._webhook)

    def get_all_data(self) -> Dict[str, List]:
        return {
            'companies': self.companies().list() or [],
            'contacts': self.contacts().list() or [],
            'deals': self.deals().list() or [],
            'products': self.products().list() or [],
            'activities': self.activities().list() or []
        }