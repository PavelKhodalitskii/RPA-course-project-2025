from fastapi import APIRouter

from api.mailing.mailing_list import MailingList
from api.core.redis import RedisConnection

mailing_router = APIRouter(prefix="/mailing")
redis = RedisConnection().redis_connection


@mailing_router.get("/mails")
async def get_mails():
    mailing_list = MailingList(redis_client=redis)
    return await mailing_list.get_all_subscribers()
