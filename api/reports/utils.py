from typing import List

from reports.base import BaseReport
from api.mailing.mailing_list import MailingList
from mailing.models import SMTPConfig, IMAPConfig, EmailMessage, EmailAttachment
from mailing.processor import MailProcessor
from config import config

async def mail_report(redis_client, report: BaseReport, mails: List[str]):
    mailing_list = MailingList(redis_client=redis_client)
    await mailing_list.update(mails)

    smtp_config = SMTPConfig(server="smtp.mail.ru", 
                                username=config.MAIL_SENDER, 
                                password=config.SMTP_PASSWORD)
    imap_config = IMAPConfig(server="imap.mail.ru", 
                                username=config.MAIL_SENDER, 
                                password=config.IMAP_PASSWORD)

    mail_processor = MailProcessor(smtp_config, imap_config)
    message = EmailMessage(subject=report.title,
                            body="",
                            recipients=list(mails),
                            sender=config.MAIL_SENDER)
    
    pdf_report = report.to_pdf()
    attachment = EmailAttachment(filename=f"Report.pdf", content=pdf_report, content_type="application/pdf")
    message.attachments.append(attachment)

    mail_processor.send_message(message)