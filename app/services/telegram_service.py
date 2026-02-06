"""
Serviço para gerenciar interações com o Telegram
"""
from typing import Dict, Any
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from app.config import settings
from app.services.nfe_service import NFeService


class TelegramService:
    """Serviço para processar mensagens e comandos do Telegram"""
    
    def __init__(self):
        self.bot = Bot(token=settings.telegram_bot_token)
        self.nfe_service = NFeService()
    
    async def process_update(self, update_data: Dict[str, Any]):
        """
        Processa uma atualização recebida do Telegram
        """
        update = Update.de_json(update_data, self.bot)
        
        if update.message:
            await self.handle_message(update)
        elif update.callback_query:
            await self.handle_callback(update)
    
    async def handle_message(self, update: Update):
        """
        Processa mensagens recebidas
        """
        message = update.message
        chat_id = message.chat_id
        text = message.text
        
        if text.startswith('/'):
            await self.handle_command(update)
        else:
            # Processar mensagem normal
            await self.bot.send_message(
                chat_id=chat_id,
                text="Mensagem recebida. Use /help para ver os comandos disponíveis."
            )
    
    async def handle_command(self, update: Update):
        """
        Processa comandos do bot
        """
        message = update.message
        chat_id = message.chat_id
        command = message.text.split()[0].lower()
        
        if command == '/start':
            await self.cmd_start(chat_id)
        elif command == '/help':
            await self.cmd_help(chat_id)
        elif command == '/nfe':
            await self.cmd_nfe(chat_id)
        else:
            await self.bot.send_message(
                chat_id=chat_id,
                text="Comando não reconhecido. Use /help para ver os comandos disponíveis."
            )
    
    async def handle_callback(self, update: Update):
        """
        Processa callbacks de botões inline
        """
        query = update.callback_query
        await query.answer()
    
    async def cmd_start(self, chat_id: int):
        """Comando /start"""
        welcome_text = (
            "🤖 Bem-vindo ao Bot de Gerenciamento de NFe!\n\n"
            "Use /help para ver os comandos disponíveis."
        )
        await self.bot.send_message(chat_id=chat_id, text=welcome_text)
    
    async def cmd_help(self, chat_id: int):
        """Comando /help"""
        help_text = (
            "📋 Comandos disponíveis:\n\n"
            "/start - Iniciar o bot\n"
            "/help - Mostrar esta mensagem\n"
            "/nfe - Listar NFes\n"
        )
        await self.bot.send_message(chat_id=chat_id, text=help_text)
    
    async def cmd_nfe(self, chat_id: int):
        """Comando /nfe"""
        nfes = await self.nfe_service.list_nfes(limit=10)
        
        if not nfes:
            await self.bot.send_message(
                chat_id=chat_id,
                text="Nenhuma NFe encontrada."
            )
            return
        
        text = "📄 NFes cadastradas:\n\n"
        for nfe in nfes:
            text += f"ID: {nfe.id} - Número: {nfe.numero}\n"
        
        await self.bot.send_message(chat_id=chat_id, text=text)
    
    async def set_webhook(self) -> Dict[str, Any]:
        """
        Configura o webhook do Telegram
        """
        if not settings.telegram_webhook_url:
            raise ValueError("TELEGRAM_WEBHOOK_URL não configurado")
        
        webhook_url = f"{settings.telegram_webhook_url}/telegram/webhook"
        result = await self.bot.set_webhook(url=webhook_url)
        return {"webhook_url": webhook_url, "success": result}
    
    async def get_webhook_info(self) -> Dict[str, Any]:
        """
        Obtém informações sobre o webhook
        """
        info = await self.bot.get_webhook_info()
        return {
            "url": info.url,
            "has_custom_certificate": info.has_custom_certificate,
            "pending_update_count": info.pending_update_count,
        }
