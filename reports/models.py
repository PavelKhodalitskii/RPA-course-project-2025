from enum import Enum


class ReportType(Enum):
    FINANCE = "finance"
    COMPLEX = "complex"

class ReportTimeType(Enum):
    MONTH = "month"
    WEEK = "week"
    YEAR = "year"