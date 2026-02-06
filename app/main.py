"""
Arquivo principal da aplicação FastAPI
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routes import telegram_routes, nfe_routes
from app.bot.bot_config import telegram_bot

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação"""
    # Startup
    logger.info("🚀 Iniciando aplicação...")
    
    # Criar e inicializar o bot
    telegram_bot.create_application()
    await telegram_bot.application.initialize()
    
    if settings.use_webhook:
        # Modo webhook
        logger.info("📡 Configurando bot em modo WEBHOOK")
        if settings.telegram_webhook_url:
            await telegram_bot.set_webhook(settings.telegram_webhook_url)
            logger.info(f"✅ Webhook configurado: {settings.telegram_webhook_url}")
        else:
            logger.warning("⚠️ TELEGRAM_WEBHOOK_URL não configurada!")
    else:
        # Modo polling (comentado - use run_bot.py para polling)
        logger.info("🔄 Bot em modo POLLING (use run_bot.py para iniciar)")
    
    yield
    
    # Shutdown
    logger.info("🛑 Encerrando aplicação...")
    if settings.use_webhook:
        await telegram_bot.delete_webhook()
    if telegram_bot.application:
        await telegram_bot.application.shutdown()
    logger.info("✅ Aplicação encerrada")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir rotas
app.include_router(telegram_routes.router, prefix="/telegram", tags=["telegram"])
app.include_router(nfe_routes.router, prefix="/nfe", tags=["nfe"])


@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
