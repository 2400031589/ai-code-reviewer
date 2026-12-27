from fastapi import APIRouter, HTTPException

from app.config import settings
from app.schemas import BlockRequest
from app.services import access

router = APIRouter()


@router.get("/devices/blocked")
def list_blocked() -> list[dict]:
    return access.list_blocked()


@router.post("/devices/block")
def block(body: BlockRequest) -> dict:
    # Refuse to block an address that is on the allowlist, so you cannot lock yourself out by mistake.
    if body.client_ip in settings.allowed_ips:
        raise HTTPException(
            status_code=400,
            detail=f"{body.client_ip} is in the allowlist. Remove it from ACR_ALLOWED_IPS first.",
        )
    access.block_device(body.client_ip, body.device, body.reason)
    return {"blocked": body.client_ip}


@router.delete("/devices/block/{client_ip}")
def unblock(client_ip: str) -> dict:
    access.unblock_device(client_ip)
    return {"unblocked": client_ip}