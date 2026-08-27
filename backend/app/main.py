import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.database.session import init_db
from app.api import health, dashboard, opportunities, firewall, agent, webhooks

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("growthos")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing GrowthOS Backend services...")
    await init_db()
    logger.info("GrowthOS Backend ready.")
    yield
    logger.info("Shutting down GrowthOS Backend services...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(health.router, prefix=settings.API_V1_STR, tags=["Health"])
app.include_router(dashboard.router, prefix=settings.API_V1_STR, tags=["Dashboard"])
app.include_router(opportunities.router, prefix=settings.API_V1_STR, tags=["Opportunities"])
app.include_router(firewall.router, prefix=settings.API_V1_STR, tags=["Firewall"])
app.include_router(agent.router, prefix=settings.API_V1_STR, tags=["Agent"])
app.include_router(webhooks.router, prefix=settings.API_V1_STR, tags=["Webhooks"])

@app.get("/")
async def root():
    return {
        "message": "Welcome to GrowthOS API",
        "docs": "/docs",
        "health": f"{settings.API_V1_STR}/health"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
