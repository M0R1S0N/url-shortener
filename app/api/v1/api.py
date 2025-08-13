from fastapi import APIRouter
from app.api.v1.routes import url, analytics

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(url.router)
api_router.include_router(analytics.router)