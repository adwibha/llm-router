"""FastAPI app: lifespan sets up DB, then we mount routers and Prometheus metrics."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app

from models.database import init_db, get_engine
from routers import chat, analytics, admin, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create engine, run migrations, then dispose on shutdown."""
    engine = get_engine()
    await init_db(engine)
    yield
    await engine.dispose()


app = FastAPI(title="LLM Router", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(health.router)
app.include_router(chat.router)
app.include_router(analytics.router)
app.include_router(admin.router)

metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
