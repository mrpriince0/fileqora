import asyncio
import contextlib

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import router
from .core.config import Settings, get_settings
from .core.jobs import JobManager
from .core.middleware import BodyLimitMiddleware, RateLimiter


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @contextlib.asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.jobs = JobManager(settings)

        async def cleaner():
            while True:
                app.state.jobs.cleanup()
                app.state.limiter.prune()
                await asyncio.sleep(settings.cleanup_interval_minutes * 60)

        task = asyncio.create_task(cleaner())
        yield
        task.cancel()

    docs = settings.enable_api_docs
    app = FastAPI(title="FILEQORA API", version="0.1.0", lifespan=lifespan, docs_url="/docs" if docs else None,
                  redoc_url=None, openapi_url="/openapi.json" if docs else None)
    app.state.settings = settings
    app.state.limiter = RateLimiter(settings.rate_limit_per_minute)
    app.add_middleware(BodyLimitMiddleware, max_bytes=(settings.max_total_mb + 1) * 1024 * 1024)
    app.add_middleware(CORSMiddleware, allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
                       allow_methods=["GET", "POST", "DELETE"], allow_headers=["*"])
    app.include_router(router)
    return app


app = create_app()
