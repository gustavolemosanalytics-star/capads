"""Aplicacao FastAPI principal do AdsPilot."""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.utils.exceptions import AdsPilotException
from app.utils.logger import logger

settings = get_settings()

app = FastAPI(
    title="AdsPilot API",
    description="Agente para criar e gerenciar campanhas no Meta Ads com inteligencia artificial",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configurar CORS dinamicamente a partir do env ALLOWED_ORIGINS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Exception Handlers ───────────────────────────────────

@app.exception_handler(AdsPilotException)
async def adspilot_exception_handler(request: Request, exc: AdsPilotException) -> JSONResponse:
    """Handler para excecoes customizadas do AdsPilot."""
    logger.error("AdsPilotException: %s (status=%d)", exc.message, exc.status_code)
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handler para excecoes nao tratadas."""
    logger.error("Excecao nao tratada: %s", str(exc), exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Erro interno do servidor"},
    )


# ─── Routers ──────────────────────────────────────────────

from app.api.auth import router as auth_router
from app.api.meta_accounts import router as accounts_router
from app.api.campaigns import router as campaigns_router
from app.api.creatives import router as creatives_router
from app.api.ai import router as ai_router
from app.api.metrics import router as metrics_router

app.include_router(auth_router, prefix="/api/v1/auth", tags=["Autenticacao"])
app.include_router(accounts_router, prefix="/api/v1/accounts", tags=["Contas de Anuncio"])
app.include_router(campaigns_router, prefix="/api/v1/campaigns", tags=["Campanhas"])
app.include_router(creatives_router, prefix="/api/v1/campaigns", tags=["Criativos"])
app.include_router(ai_router, prefix="/api/v1/ai", tags=["Inteligencia Artificial"])
app.include_router(metrics_router, prefix="/api/v1/campaigns", tags=["Metricas"])


# ─── Health Check ─────────────────────────────────────────

@app.get("/health")
async def health() -> dict:
    """Endpoint de health check para o Railway."""
    return {"status": "ok", "service": "adspilot-api"}


# ─── Startup ──────────────────────────────────────────────

@app.on_event("startup")
async def on_startup() -> None:
    """Acoes executadas ao iniciar a aplicacao."""
    logger.info("AdsPilot API iniciando...")
    logger.info("CORS origins: %s", settings.CORS_ORIGINS)

    from app.database import check_db_connection
    if await check_db_connection():
        logger.info("Conexao com o banco de dados OK")
    else:
        logger.warning("Nao foi possivel conectar ao banco de dados")

    logger.info("AdsPilot API pronta!")
