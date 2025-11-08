from typing import List, Optional
from enum import Enum

from pydantic import BaseModel, Field


class DealStage(str, Enum):
    NEW = "NEW"
    PREPARATION = "PREPARATION"
    PREPAYMENT_INVOICE = "PREPAYMENT_INVOICE"
    EXECUTING = "EXECUTING"
    FINAL_INVOICE = "FINAL_INVOICE"
    WON = "WON"
    LOSE = "LOSE"
    APOLOGY = "APOLOGY"

class DealType(str, Enum):
    GOODS = "GOODS"
    SERVICES = "SERVICES"
    PAYMENT = "PAYMENT"

class DealSource(str, Enum):
    STORE = "STORE"
    PARTNER = "PARTNER"
    RECOMMENDATION = "RECOMMENDATION"
    ADVERTISING = "ADVERTISING"
    EXHIBITION = "EXHIBITION"
    OTHER = "OTHER"

class PhoneModel(BaseModel):
    VALUE: str
    VALUE_TYPE: str = "WORK"

class EmailModel(BaseModel):
    VALUE: str
    VALUE_TYPE: str = "WORK"

class WebModel(BaseModel):
    VALUE: str

class ContactModel(BaseModel):
    ID: Optional[int] = None
    NAME: Optional[str] = None
    LAST_NAME: Optional[str] = None
    PHONE: Optional[List[PhoneModel]] = None
    EMAIL: Optional[List[EmailModel]] = None
    POST: Optional[str] = None

class CompanyModel(BaseModel):
    ID: Optional[int] = None
    TITLE: Optional[str] = None
    PHONE: Optional[List[PhoneModel]] = None
    EMAIL: Optional[List[EmailModel]] = None
    ADDRESS: Optional[str] = None

class DealModel(BaseModel):
    ID: int 
    TITLE: str
    STAGE_ID: DealStage = None
    TYPE_ID: Optional[DealType] = None
    CATEGORY_ID: Optional[int] = None
    OPPORTUNITY: Optional[float] = None
    CURRENCY_ID: Optional[str] = None
    COMPANY_ID: Optional[int] = None
    CONTACT_ID: Optional[int] = None
    ASSIGNED_BY_ID: Optional[int] = None
    CREATED_BY_ID: Optional[int] = None
    MODIFY_BY_ID: Optional[int] = None
    BEGINDATE: Optional[str] = None
    CLOSEDATE: Optional[str] = None
    DATE_CREATE: Optional[str] = None
    DATE_MODIFY: Optional[str] = None
    SOURCE_ID: Optional[DealSource | str] = None
    SOURCE_DESCRIPTION: Optional[str] = None
    COMMENTS: Optional[str] = None
    IS_NEW: Optional[str] = None
    IS_RECURRING: Optional[str] = None
    IS_RETURN_CUSTOMER: Optional[str] = None
    UF_CRM_1762420664: Optional[str] = None
    
    COMPANY: Optional[CompanyModel] = None 
    CONTACT: Optional[ContactModel] = None 
    
    class Config:
        validate_by_name = True
        use_enum_values = True

    @property
    def VIN(self):
        return self.UF_CRM_1762420664

    def model_dump_flat(self):
        dump = self.model_dump()

        dump['VIN'] = self.VIN
        dump['COMPANY'] = dump['COMPANY'].ID if dump['COMPANY'] else None
        dump['CONTACT'] = dump['CONTACT'].ID if dump['CONTACT'] else None

        return dump