from typing import List, Optional
from uuid import uuid4
from datetime import datetime

from pydantic import BaseModel, Field, EmailStr, validator

from api.reports.models import ReportTimeType, ReportType


class MailDate(BaseModel):
    type: str  # "every_month", "every_week", "specific_date"
    value: str  # "15" (day of month), "monday" (day of week), "2023-12-25" (date)

class ReportRule(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    mail_to: List[EmailStr] = Field(..., min_items=1)
    report_time_type: ReportTimeType
    report_type: ReportType
    mail_date: MailDate
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    @validator('mail_date')
    def validate_mail_date(cls, v):
        if v.type == "every_month":
            try:
                day = int(v.value)
                if not 1 <= day <= 31:
                    raise ValueError
            except ValueError:
                raise ValueError("For 'every_month', value must be a number between 1 and 31")
        elif v.type == "every_week":
            valid_days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
            if v.value.lower() not in valid_days:
                raise ValueError(f"For 'every_week', value must be one of {valid_days}")
        elif v.type == "specific_date":
            try:
                datetime.strptime(v.value, "%Y-%m-%d")
            except ValueError:
                raise ValueError("For 'specific_date', value must be in YYYY-MM-DD format")
        else:
            raise ValueError("mail_date.type must be 'every_month', 'every_week', or 'specific_date'")
        return v


class ReportRuleCreate(BaseModel):
    mail_to: List[EmailStr] = Field(..., min_items=1)
    report_time_type: ReportTimeType
    report_type: ReportType
    mail_date: MailDate
    is_active: bool = True


class ReportRuleUpdate(BaseModel):
    mail_to: Optional[List[EmailStr]] = Field(None, min_items=1)
    report_time_type: Optional[ReportTimeType] = None
    report_type: Optional[ReportType] = None
    mail_date: Optional[MailDate] = None
    is_active: Optional[bool] = None