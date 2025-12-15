import asyncio
import threading
from datetime import datetime, timedelta
from typing import Dict, Any
import time

from api.core.redis import RedisConnection
from api.mailing.models import MailDate, ReportRule
from reports.models import ReportType, ReportTimeType
from reports.finance_report import FinanceReport
from reports.data import ReportData
from reports.base import generate_report
from api.reports.utils import mail_report


class RulesExecutor:
    def __init__(self):
        self._running = False
        self._thread = None
        self._redis = RedisConnection().redis_connection
        self._rules_key = "report_rules"
        
    def start(self):
        """Запускает процесс проверки правил в отдельном потоке"""
        if self._running:
            return
            
        self._running = True
        self._thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self._thread.start()
        
    def stop(self):
        """Останавливает процесс проверки правил"""
        self._running = False
        if self._thread:
            self._thread.join()
            
    def _run_scheduler(self):
        """Основной цикл планировщика правил"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        while self._running:
            try:
                loop.run_until_complete(self._check_and_execute_rules())
                # Ждем 2 минуты перед следующей проверкой
                for _ in range(120):  # 120 раз по 1 секунде = 2 минуты
                    if not self._running:
                        break
                    time.sleep(1)
            except Exception as e:
                print(f"Ошибка в планировщике правил: {e}")
                # Ждем 2 минуты перед повторной попыткой
                for _ in range(120):
                    if not self._running:
                        break
                    time.sleep(1)
                    
    async def _check_and_execute_rules(self):
        """Проверяет, какие правила должны быть выполнены в текущий момент"""
        try:
            # Получаем все правила из Redis
            rules_data = await self._redis.hgetall(self._rules_key)
            
            for rule_id, rule_json in rules_data.items():
                try:
                    rule = ReportRule.parse_raw(rule_json)
                    
                    # Пропускаем неактивные правила
                    if not rule.is_active:
                        continue
                        
                    # Проверяем, нужно ли выполнить правило сейчас
                    if self._should_execute_rule(rule):
                        await self._execute_rule(rule)
                        
                except Exception as e:
                    print(f"Ошибка при обработке правила {rule_id}: {e}")
                    
        except Exception as e:
            print(f"Ошибка при получении правил из Redis: {e}")
            
    def _should_execute_rule(self, rule: ReportRule) -> bool:
        mail_date = rule.mail_date
        current_time = datetime.now()
        current_date = current_time.date()
        current_weekday = current_date.strftime("%A").lower()  # monday, tuesday, etc.
        current_day = current_date.day
        current_month = current_date.month

        if mail_date.type == "every_month":
            # Проверяем, совпадает ли текущий день с указанным в правиле
            try:
                target_day = int(mail_date.value)
                return current_day == target_day
            except ValueError:
                print(f"Неверное значение дня месяца в правиле {rule.id}: {mail_date.value}")
                return False
                
        elif mail_date.type == "every_week":
            # Проверяем, совпадает ли текущий день недели с указанным в правиле
            target_weekday = mail_date.value.lower()
            return current_weekday == target_weekday
            
        elif mail_date.type == "specific_date":
            # Проверяем, совпадает ли текущая дата с указанной в правиле
            try:
                target_date = datetime.strptime(mail_date.value, "%Y-%m-%d").date()
                return current_date == target_date
            except ValueError:
                print(f"Неверный формат даты в правиле {rule.id}: {mail_date.value}")
                return False
                
        return False
        
    async def _execute_rule(self, rule: ReportRule):
        """Выполняет правило - создает отчет и отправляет по почте"""
        try:
            print(f"Выполняется правило {rule.id} для рассылки {rule.mail_to}")
            
            # Загружаем данные для отчета
            report_data = ReportData()
            await report_data.load_data()
            
            # Создаем отчет в зависимости от типа
            if rule.report_type == ReportType.FINANCE:
                report = FinanceReport(data=report_data)
                # Отправляем финансовый отчет
                await mail_report(
                    redis_client=self._redis,
                    report=report,
                    mails=rule.mail_to,
                )
            elif rule.report_type == ReportType.COMPLEX:
                reports = [FinanceReport(data=report_data)]
                html_content = generate_report(reports=reports)
                # Для комплексного отчета отправляем HTML-контент
                await mail_report(
                    redis_client=self._redis,
                    report=html_content,
                    mails=rule.mail_to,                    
                    is_html=True
                )
                
            print(f"Правило {rule.id} успешно выполнено")
            
        except Exception as e:
            print(f"Ошибка при выполнении правила {rule.id}: {e}")