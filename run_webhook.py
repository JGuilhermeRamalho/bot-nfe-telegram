"""
Script para iniciar o bot em modo webhook com FastAPI
"""
import uvicorn
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

if __name__ == "__main__":
    print("🚀 Iniciando FastAPI com webhook do Telegram...")
    print("📡 O bot receberá updates via webhook")
    print("⚠️  Certifique-se de que USE_WEBHOOK=true no .env")
    print("⚠️  Configure TELEGRAM_WEBHOOK_URL com URL HTTPS válida")
    print("")
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
