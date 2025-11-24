from typing import List, Optional

from pydantic import BaseModel


class ReportCreationSettings(BaseModel):
    mail_to: Optional[List[str]] = None
