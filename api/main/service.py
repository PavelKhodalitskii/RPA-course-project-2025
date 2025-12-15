from fastapi import FastAPI, APIRouter, HTTPException

from api.reports.service import reports_router
from api.mailing.service import mailing_router
from config import config


app = FastAPI(root_path=config.API_PREFIX)
main_router = APIRouter()

@main_router.get("/")
async def index():
    return {"message": "Reports generator"}

main_router.include_router(reports_router)
main_router.include_router(mailing_router)

app.include_router(main_router)
