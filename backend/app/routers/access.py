from fastapi import APIRouter, Query

from app.schemas import AccessSummary
from app.services import access

router = APIRouter()


@router.get("/access", response_model=AccessSummary)
def get_access_summary(limit: int = Query(default=20, ge=1, le=200)) -> dict:
    return access.summary(limit)