"""
AEGIS — Authentic Interview Intelligence Platform
Backend API v2.0
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from app.core.config import settings
from app.core.database import create_tables, AsyncSessionLocal
from app.api import auth, sessions, streaming, analytics, questions


# ── Lifespan ─────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print(f"⚡ AEGIS v{settings.APP_VERSION} starting — {settings.ENVIRONMENT}")
    await create_tables()

    # Seed questions
    async with AsyncSessionLocal() as db:
        await questions.seed_questions(db)
        await db.commit()

    print("✔ Database ready")
    yield
    # Shutdown
    print("AEGIS backend stopped")


# ── Application ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="AEGIS API",
    description="Authentic Interview Intelligence Platform — GPT-4o + Anti-Cheat + ML Scoring",
    version=settings.APP_VERSION,
    docs_url="/docs" if settings.DEBUG or settings.ENVIRONMENT == "development" else None,
    redoc_url="/redoc" if settings.DEBUG or settings.ENVIRONMENT == "development" else None,
    lifespan=lifespan,
)

# ── Middleware ────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
API_PREFIX = "/api/v1"

app.include_router(auth.router,      prefix=API_PREFIX)
app.include_router(sessions.router,  prefix=API_PREFIX)
app.include_router(streaming.router, prefix=API_PREFIX)
app.include_router(analytics.router, prefix=API_PREFIX)
app.include_router(questions.router, prefix=API_PREFIX)


# ── Health ────────────────────────────────────────────────────────────────────
@app.get("/api/health")
async def health():
    return {
        "status": "online",
        "platform": f"AEGIS v{settings.APP_VERSION}",
        "environment": settings.ENVIRONMENT,
        "proctoring": settings.PROCTORING_ENABLED,
        "ai_model": settings.OPENAI_MODEL,
    }


@app.get("/")
async def root():
    return JSONResponse({
        "platform": "AEGIS — Authentic Interview Intelligence",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/api/health",
    })


# ── Error Handlers ────────────────────────────────────────────────────────────
@app.exception_handler(404)
async def not_found(request, exc):
    return JSONResponse({"detail": "Resource not found"}, status_code=404)


@app.exception_handler(500)
async def server_error(request, exc):
    return JSONResponse({"detail": "Internal server error"}, status_code=500)


# ── Entry Point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.ENVIRONMENT == "development",
        log_level="info",
    )
