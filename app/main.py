from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.routing import Match
import logging
from contextlib import asynccontextmanager
import httpx

from .config import (
    JE_CMS_API_BASE_URL,
    JE_CMS_API_TOKEN,
    JE_WEB_BASE_URL,
    JE_API_ROOT_PATH,
    JE_API_CORS_ORIGINS,
    JE_API_CORS_ORIGINS_REGEX,
)
from .dependencies import parse_cors_origins
from .routers import blog, calendar, health
from .routers import copyright as copyright_router

logger = logging.getLogger("fastapi.cms")


@asynccontextmanager
async def lifespan(app: FastAPI):
    missing = [
        name
        for name, value in (
            ("JE_CMS_API_BASE_URL", JE_CMS_API_BASE_URL),
            ("JE_CMS_API_TOKEN", JE_CMS_API_TOKEN),
            ("JE_WEB_BASE_URL", JE_WEB_BASE_URL),
            ("JE_API_CORS_ORIGINS", JE_API_CORS_ORIGINS),
        )
        if not value
    ]
    if missing:
        raise RuntimeError(
            f"Missing required environment variables: {', '.join(missing)}"
        )
    app.state.cms_client = httpx.AsyncClient(
        base_url=f"{JE_CMS_API_BASE_URL}/api",
        headers={"Authorization": f"Bearer {JE_CMS_API_TOKEN}"},
        timeout=10.0,
    )
    yield
    await app.state.cms_client.aclose()

app = FastAPI(
    title="Jona Ebert (they/them)",
    version="26.12.11",
    summary="Jona Ebert's Personal Website API",
    lifespan=lifespan,
    root_path=JE_API_ROOT_PATH,
    redirect_slashes=False,
)



class TrailingSlashMiddleware:
    """Serve ``/x`` like ``/x/`` without a redirect.

    Starlette's own redirect builds an absolute URL that loses the proxy
    prefix (``/api``) and the scheme behind Traefik, so it ends up on the
    frontend. Rewriting the path internally avoids the redirect entirely.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] in ("http", "websocket"):
            path = scope["path"]
            if path != "/" and not path.endswith("/"):
                candidate = {**scope, "path": path + "/"}
                routes = scope["app"].router.routes if "app" in scope else []
                plain = {**scope}
                if (
                    not any(r.matches(plain)[0] == Match.FULL for r in routes)
                    and any(r.matches(candidate)[0] == Match.FULL for r in routes)
                ):
                    scope = {**scope, "path": path + "/"}
                    if scope.get("raw_path"):
                        scope["raw_path"] = scope["raw_path"] + b"/"
        await self.app(scope, receive, send)


# CORS middleware
origins = parse_cors_origins(JE_API_CORS_ORIGINS)

if "*" in origins:
    raise RuntimeError(
        "CORS allow_credentials=True is incompatible with wildcard origin '*'. "
        "Please specify explicit origins in JE_API_CORS_ORIGINS."
    )

cors_args = {
    "allow_origins": origins,
    "allow_credentials": True,
    "allow_methods": ["*"],
    "allow_headers": ["*"],
    "expose_headers": ["Content-Disposition"],
}
if JE_API_CORS_ORIGINS_REGEX is not None:
    origins_regexes = parse_cors_origins(JE_API_CORS_ORIGINS_REGEX)
    if origins_regexes:
        cors_args["allow_origin_regex"] = "|".join(
            f"(?:{r})" for r in origins_regexes)

app.add_middleware(CORSMiddleware, **cors_args)
app.add_middleware(TrailingSlashMiddleware)

# Include routers
app.include_router(blog.router, prefix="/blog", tags=["blog"])
app.include_router(calendar.router, prefix="/calendar", tags=["calendar"])
app.include_router(copyright_router.router,
                   prefix="/copyright", tags=["copyright"])
app.include_router(health.router, prefix="/health", tags=["health"])
