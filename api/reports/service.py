from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

from reports.finance_report import FinanceReport
from reports.data import ReportData
from reports.base import generate_report

from api.core.redis import RedisConnection
from api.reports.models import ReportCreationSettings
from api.reports.utils import mail_report

from config import config


reports_router = APIRouter(prefix="/reports")
template_dir = Path("reports") / "templates"
redis = RedisConnection().redis_connection

@reports_router.post("/finance_report")
async def generate_finance_report(creation_settings: ReportCreationSettings):
    report_data = ReportData()
    await report_data.load_data()
    
    report = FinanceReport(data=report_data)
    html_content = report.to_html()

    temp_file = Path("temp_report.html")
    temp_file.write_text(html_content, encoding='utf-8')

    if creation_settings.mail_to:
        await mail_report(redis_client=redis, report=report, mails=creation_settings.mail_to)

    return FileResponse(temp_file, filename="finance_report.html", media_type="text/html")


@reports_router.post("/complex_report")
async def genreate_complex_report():
    report_data = ReportData()
    await report_data.load_data()

    reports = [FinanceReport(data=report_data),]
    html_content = generate_report(reports=reports)
    
    temp_file = Path("temp_complex_report.html")
    temp_file.write_text(html_content, encoding='utf-8')

    return FileResponse(temp_file, filename="complex_report.html", media_type="text/html")



