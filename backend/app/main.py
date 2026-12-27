import secrets
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.db import init_db
from app.routers import access, analysis, audit, dashboard, devices, files, health
from app.routers import auth as auth_router
from app.services import access as access_service
from app.services import auth
from app.services.workspace import WorkspaceError


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


# API documentation is shown only in debug mode, so the public site does not list its routes.
app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url=None,
    openapi_url="/openapi.json" if settings.debug else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

# Paths that work before login. Everything else under /api needs an approved device and a session.
OPEN_PATHS = {"/api/health", "/api/auth/status"}
# Read-only log endpoints are not logged, so viewing the logs does not fill them.
UNLOGGED_PREFIXES = ("/api/access", "/api/audit", "/api/devices")


@app.middleware("http")
async def access_control(request: Request, call_next):
    """Identify the device, enforce blocklist, allowlist, device approval and login, then log the request."""
    path = request.url.path
    if not path.startswith("/api") or request.method == "OPTIONS":
        return await call_next(request)

    existing_device = request.cookies.get(auth.DEVICE_COOKIE)
    device_id = existing_device or secrets.token_hex(16)
    request.state.device_id = device_id

    ip = access_service.client_ip(request)
    user_agent = request.headers.get("user-agent", "")
    device = auth.get_or_create_device(
        device_id, ip, user_agent, auto_approve=auth.is_trusted_local(request)
    )

    is_open = path in OPEN_PATHS
    needs_device = settings.require_login and not is_open
    needs_session = settings.require_login and not is_open and path != "/api/auth/login"
    device_ok = device["status"] == "approved"
    session_ok = auth.session_valid(request.cookies.get(auth.SESSION_COOKIE), device_id)

    response = None
    if access_service.is_blocked(ip):
        response = JSONResponse(status_code=403, content={"detail": f"Device {ip} is blocked"})
    elif not access_service.is_allowed(ip):
        response = JSONResponse(status_code=403, content={"detail": f"Access denied for {ip}"})
    elif needs_device and not device_ok:
        response = JSONResponse(
            status_code=403,
            content={"detail": "This device is waiting for owner approval."},
        )
    elif needs_session and not session_ok:
        response = JSONResponse(status_code=401, content={"detail": "Login required"})

    if not path.startswith(UNLOGGED_PREFIXES):
        access_service.log_access(ip, user_agent, request.method, path, allowed=response is None)

    if response is None:
        response = await call_next(request)

    if existing_device is None:
        response.set_cookie(
            auth.DEVICE_COOKIE,
            device_id,
            httponly=True,
            samesite="strict",
            secure=settings.cookie_secure,
            max_age=60 * 60 * 24 * 365,
        )
    return response


@app.exception_handler(WorkspaceError)
async def workspace_error_handler(request: Request, exc: WorkspaceError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


app.include_router(health.router, prefix="/api")
app.include_router(auth_router.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api/dashboard")
app.include_router(files.router, prefix="/api")
app.include_router(analysis.router, prefix="/api")
app.include_router(access.router, prefix="/api")
app.include_router(audit.router, prefix="/api")
app.include_router(devices.router, prefix="/api")