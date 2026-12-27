from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field

from app.config import settings
from app.services import auth

router = APIRouter()


class LoginBody(BaseModel):
    password: str = Field(min_length=1, max_length=200)


@router.get("/auth/status")
def status(request: Request) -> dict:
    device_id = request.state.device_id
    device = auth.get_device(device_id)
    return {
        "needs_setup": auth.get_owner_hash() is None,
        "device_id": device_id,
        "device_status": device["status"] if device else "pending",
        "logged_in": auth.session_valid(request.cookies.get(auth.SESSION_COOKIE), device_id),
        "require_login": settings.require_login,
    }


@router.post("/auth/login")
def login(body: LoginBody, request: Request, response: Response) -> dict:
    device_id = request.state.device_id
    stored = auth.get_owner_hash()
    if stored is None:
        raise HTTPException(status_code=409, detail="Owner password is not set. Run: python -m app.cli set-password")

    if auth.login_locked(device_id):
        raise HTTPException(status_code=429, detail="Too many wrong passwords. Try again in 15 minutes.")

    if not auth.verify_password(body.password, stored):
        auth.record_failure(device_id)
        raise HTTPException(status_code=401, detail="Wrong password")

    auth.clear_failures(device_id)
    token = auth.create_session(device_id)
    response.set_cookie(
        auth.SESSION_COOKIE,
        token,
        httponly=True,
        samesite="strict",
        secure=settings.cookie_secure,
        max_age=settings.session_hours * 3600,
    )
    return {"ok": True}


@router.post("/auth/logout")
def logout(request: Request, response: Response) -> dict:
    auth.delete_session(request.cookies.get(auth.SESSION_COOKIE))
    response.delete_cookie(auth.SESSION_COOKIE)
    return {"ok": True}


@router.get("/auth/devices")
def devices() -> list[dict]:
    return auth.list_devices()


@router.post("/auth/devices/{device_id}/approve")
def approve(device_id: str) -> dict:
    auth.set_device_status(device_id, "approved")
    return {"ok": True}


@router.post("/auth/devices/{device_id}/revoke")
def revoke(device_id: str, request: Request) -> dict:
    if device_id == request.state.device_id:
        raise HTTPException(status_code=400, detail="You cannot revoke the device you are using.")
    auth.set_device_status(device_id, "revoked")
    return {"ok": True}