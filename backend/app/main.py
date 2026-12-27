from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.db import init_db
from app.routers import access, analysis, audit, dashboard, devices, files, health
from app.services import access as access_service
from app.services.workspace import WorkspaceError


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Read-only log endpoints are not logged, so viewing the logs does not fill them.
UNLOGGED_PREFIXES = ("/api/access", "/api/audit", "/api/devices")


@app.middleware("http")
async def access_control(request: Request, call_next):
    """Log every API request, then refuse blocked or non-allowed devices."""
    path = request.url.path
    if not path.startswith("/api") or path.startswith(UNLOGGED_PREFIXES) or request.method == "OPTIONS":
        return await call_next(request)

    ip = access_service.client_ip(request)
    user_agent = request.headers.get("user-agent", "")
    blocked_by_list = access_service.is_blocked(ip)
    allowed = access_service.is_allowed(ip) and not blocked_by_list
    access_service.log_access(ip, user_agent, request.method, path, allowed)

    if blocked_by_list:
        return JSONResponse(status_code=403, content={"detail": f"Device {ip} is blocked"})
    if not allowed:
        return JSONResponse(status_code=403, content={"detail": f"Access denied for {ip}"})
    return await call_next(request)


@app.exception_handler(WorkspaceError)
async def workspace_error_handler(request: Request, exc: WorkspaceError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


app.include_router(health.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api/dashboard")
app.include_router(files.router, prefix="/api")
app.include_router(analysis.router, prefix="/api")
app.include_router(access.router, prefix="/api")
app.include_router(audit.router, prefix="/api")
app.include_router(devices.router, prefix="/api")