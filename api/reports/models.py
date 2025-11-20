from enum import Enum
from typing import List, Optional

from pydantic import BaseModel


class ReportType(str, Enum):
    FINANCE = "finance"
    COMPLEX = "complex"

class ReportTimeType(str, Enum):
    MONTH = "month"
    WEEK = "week"
    YEAR = "year"

class ReportCreationSettings(BaseModel):
    mail_to: Optional[List[str]] = None
