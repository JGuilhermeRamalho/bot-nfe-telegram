"""
Rotas para integração com Telegram
"""
import logging
from fastapi import APIRouter, Request, HTTPException, Header
from telegram import Update
from app.config import settings
from app.bot.bot_config import telegram_bot

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/webhook")
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str = Header(None)
):
    """
    Webhook para receber updates do Telegram
    
    Este endpoint recebe updates do Telegram e os processa através
    dos handlers configurados no bot.
    """
    try:
        # Validar secret token (se configurado)
        if settings.telegram_webhook_secret:
            if x_telegram_bot_api_secret_token != settings.telegram_webhook_secret:
                logger.warning("⚠️ Tentativa de acesso com token inválido")
                raise HTTPException(status_code=403, detail="Forbidden")
        
        # Obter dados do update
        update_data = await request.json()
        logger.debug(f"📥 Update recebido: {update_data.get('update_id')}")
        
        # Criar objeto Update do python-telegram-bot
        update = Update.de_json(update_data, telegram_bot.application.bot)
        
        # Processar update através da aplicação do bot
        await telegram_bot.application.process_update(update)
        
        return {"ok": True}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao processar webhook: {e}", exc_info=True)
        # Retornar 200 mesmo com erro para evitar reenvios do Telegram
        return {"ok": False, "error": str(e)}


@router.post("/set-webhook")
async def set_webhook(webhook_url: str = None):
    """
    Configura o webhook do Telegram manualmente
    
    Args:
        webhook_url: URL do webhook (opcional, usa config se não fornecida)
    """
    try:
        url = webhook_url or settings.telegram_webhook_url
        
        if not url:
            raise HTTPException(
                status_code=400,
                detail="webhook_url não fornecida e TELEGRAM_WEBHOOK_URL não configurada"
            )
        
        # Configurar webhook
        await telegram_bot.application.bot.set_webhook(
            url=url,
            secret_token=settings.telegram_webhook_secret,
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True
        )
        
        # Verificar configuração
        info = await telegram_bot.application.bot.get_webhook_info()
        
        logger.info(f"✅ Webhook configurado: {url}")
        
        return {
            "status": "success",
            "webhook_url": info.url,
            "pending_updates": info.pending_update_count,
            "last_error_date": info.last_error_date,
            "last_error_message": info.last_error_message
        }
        
    except Exception as e:
        logger.error(f"❌ Erro ao configurar webhook: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/delete-webhook")
async def delete_webhook():
    """
    Remove o webhook do Telegram
    
    Use isso para voltar ao modo polling ou reconfigurar o webhook.
    """
    try:
        await telegram_bot.application.bot.delete_webhook(drop_pending_updates=True)
        logger.info("✅ Webhook removido")
        
        return {
            "status": "success",
            "message": "Webhook removido com sucesso"
        }
        
    except Exception as e:
        logger.error(f"❌ Erro ao remover webhook: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/webhook-info")
async def get_webhook_info():
    """
    Obtém informações sobre o webhook configurado
    """
    try:
        info = await telegram_bot.application.bot.get_webhook_info()
        
        return {
            "url": info.url,
            "has_custom_certificate": info.has_custom_certificate,
            "pending_update_count": info.pending_update_count,
            "ip_address": info.ip_address,
            "last_error_date": info.last_error_date,
            "last_error_message": info.last_error_message,
            "last_synchronization_error_date": info.last_synchronization_error_date,
            "max_connections": info.max_connections,
            "allowed_updates": info.allowed_updates
        }
        
    except Exception as e:
        logger.error(f"❌ Erro ao obter info do webhook: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/bot-info")
async def get_bot_info():
    """
    Obtém informações sobre o bot
    """
    try:
        me = await telegram_bot.application.bot.get_me()
        
        return {
            "id": me.id,
            "username": me.username,
            "first_name": me.first_name,
            "can_join_groups": me.can_join_groups,
            "can_read_all_group_messages": me.can_read_all_group_messages,
            "supports_inline_queries": me.supports_inline_queries
        }
        
    except Exception as e:
        logger.error(f"❌ Erro ao obter info do bot: {e}")
        raise HTTPException(status_code=500, detail=str(e))
