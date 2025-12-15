from typing import List
from datetime import datetime

from fastapi import APIRouter, HTTPException

from api.mailing.mailing_list import MailingList
from api.core.redis import RedisConnection
from api.mailing.models import ReportRule, ReportRuleCreate, ReportRuleUpdate


mailing_router = APIRouter(prefix="/mailing")
redis = RedisConnection().redis_connection

def get_rules_key() -> str:
    return "report_rules"

def get_rule_key(rule_id: str) -> str:
    return f"report_rule:{rule_id}"

@mailing_router.get("/mails")
async def get_mails():
    mailing_list = MailingList(redis_client=redis)
    return await mailing_list.get_all_subscribers()

@mailing_router.post("/", response_model=ReportRule)
async def create_rule(rule_create: ReportRuleCreate):
    rule = ReportRule(
        mail_to=rule_create.mail_to,
        report_time_type=rule_create.report_time_type,
        report_type=rule_create.report_type,
        mail_date=rule_create.mail_date,
        is_active=rule_create.is_active
    )
    rule_data = rule.json()
    await redis.hset(get_rules_key(), rule.id, rule_data)
    return rule

@mailing_router.get("/{rule_id}", response_model=ReportRule)
async def get_rule(rule_id: str):
    rule_data = await redis.hget(get_rules_key(), rule_id)
    if not rule_data:
        raise HTTPException(status_code=404, detail="Rule not found")
    return ReportRule.parse_raw(rule_data)

@mailing_router.get("/", response_model=List[ReportRule])
async def get_all_rules():
    rules_data = await redis.hgetall(get_rules_key())
    return [ReportRule.parse_raw(data) for data in rules_data.values()]


@mailing_router.put("/{rule_id}", response_model=ReportRule)
async def update_rule(rule_id: str, rule_update: ReportRuleUpdate):
    rule_data = await redis.hget(get_rules_key(), rule_id)
    if not rule_data:
        raise HTTPException(status_code=404, detail="Rule not found")
    
    rule = ReportRule.parse_raw(rule_data)
    
    # Обновляем поля
    for field, value in rule_update.dict(exclude_unset=True).items():
        if value is not None:
            setattr(rule, field, value)
    
    rule.updated_at = datetime.now()
    await redis.hset(get_rules_key(), rule.id, rule.json())
    return rule

@mailing_router.delete("/{rule_id}")
async def delete_rule(rule_id: str):
    result = await redis.hdel(get_rules_key(), rule_id)
    if not result:
        raise HTTPException(status_code=404, detail="Rule not found")
    return {"message": "Rule deleted successfully"}