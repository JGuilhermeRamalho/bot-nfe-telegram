"""
Script para executar o bot em modo polling (desenvolvimento)
"""
import asyncio
import signal
from app.bot.bot_config import telegram_bot
from app.utils.logging_config import logger


async def main():
    """Função principal para executar o bot"""
    logger.info("=" * 60)
    logger.info("Iniciando Bot NFe Telegram")
    logger.info("=" * 60)
    
    # Criar aplicação
    telegram_bot.create_application()
    
    # Setup de graceful shutdown
    loop = asyncio.get_event_loop()
    stop_event = asyncio.Event()
    
    def signal_handler(signum, frame):
        logger.info(f"Sinal {signum} recebido, parando bot...")
        loop.create_task(stop_event.set())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Iniciar bot
        await telegram_bot.start_polling()
        
        # Aguardar até receber sinal de parada
        await stop_event.wait()
        
    except Exception as e:
        logger.error(f"Erro ao executar bot: {e}", exc_info=True)
    
    finally:
        # Parar bot
        await telegram_bot.stop_polling()
        logger.info("Bot finalizado")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot interrompido pelo usuário")
