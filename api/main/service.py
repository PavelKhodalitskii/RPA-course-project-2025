from fastapi import FastAPI, APIRouter, HTTPException

from config import config
from api.reports.service import reports_router


app = FastAPI(root_path=config.API_PREFIX)
main_router = APIRouter()

@main_router.get("/")
async def index():
    return {"message": "Reports generator"}

main_router.include_router(reports_router)
app.include_router(main_router)
