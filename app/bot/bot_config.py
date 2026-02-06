"""
Configuração e inicialização do Bot do Telegram
"""
import logging
from telegram import Update, BotCommand
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes
)
from app.config import settings
from app.utils.logging_config import logger

# Logger específico para o bot
bot_logger = logging.getLogger(__name__)


class TelegramBot:
    """Classe para gerenciar o bot do Telegram"""
    
    def __init__(self):
        """Inicializa o bot"""
        self.token = settings.telegram_bot_token
        self.application: Application = None
        bot_logger.info("TelegramBot inicializado")
    
    def create_application(self) -> Application:
        """
        Cria a aplicação do bot
        
        Returns:
            Application configurada
        """
        if self.application:
            return self.application
        
        # Criar aplicação
        self.application = (
            Application.builder()
            .token(self.token)
            .concurrent_updates(True)  # Processar updates simultaneamente
            .build()
        )
        
        # Registrar handlers
        self._register_handlers()
        
        bot_logger.info("Application do bot criada com sucesso")
        return self.application
    
    def _register_handlers(self):
        """Registra todos os handlers do bot"""
        from app.bot.handlers import (
            start_handler,
            help_handler,
            relatorio_handler,
            buscar_handler,
            listar_handler,
            message_handler,
            button_callback_handler,
            document_handler,
            error_handler
        )
        
        # Comandos
        self.application.add_handler(CommandHandler("start", start_handler))
        self.application.add_handler(CommandHandler("help", help_handler))
        self.application.add_handler(CommandHandler("relatorio", relatorio_handler))
        self.application.add_handler(CommandHandler("buscar", buscar_handler))
        self.application.add_handler(CommandHandler("listar", listar_handler))
        
        # Documentos (para upload de XML de NFe) - ANTES de mensagens de texto
        self.application.add_handler(
            MessageHandler(filters.Document.ALL, document_handler)
        )
        
        # Callback de botões inline
        self.application.add_handler(
            CallbackQueryHandler(button_callback_handler)
        )
        
        # Mensagens de texto (não comandos)
        self.application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler)
        )
        
        # Error handler
        self.application.add_error_handler(error_handler)
        
        bot_logger.info("Handlers registrados")
    
    async def setup_bot_commands(self):
        """
        Configura os comandos do bot no menu do Telegram
        """
        commands = [
            BotCommand("start", "Iniciar o bot"),
            BotCommand("help", "Mostrar ajuda"),
            BotCommand("relatorio", "Ver relatórios e estatísticas"),
            BotCommand("listar", "Listar NFes cadastradas"),
            BotCommand("buscar", "Buscar NFe por chave de acesso"),
        ]
        
        await self.application.bot.set_my_commands(commands)
        bot_logger.info("Comandos do bot configurados no menu")
    
    async def start_polling(self):
        """
        Inicia o bot em modo polling (para desenvolvimento)
        """
        bot_logger.info("Iniciando bot em modo polling...")
        
        # Inicializar aplicação
        await self.application.initialize()
        await self.application.start()
        
        # Verificar se o bot está acessível
        try:
            me = await self.application.bot.get_me()
            bot_logger.info(f"✅ Bot conectado: @{me.username} (ID: {me.id})")
        except Exception as e:
            bot_logger.error(f"❌ Erro ao conectar com o bot: {e}")
            raise ValueError(
                "Token do Telegram inválido! "
                "Obtenha um token válido em https://t.me/BotFather e "
                "atualize a variável TELEGRAM_BOT_TOKEN no arquivo .env"
            )
        
        # Configurar comandos
        await self.setup_bot_commands()
        
        # Iniciar polling
        await self.application.updater.start_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True  # Ignorar updates pendentes
        )
        
        bot_logger.info("✅ Bot iniciado com sucesso em modo polling!")
    
    async def stop_polling(self):
        """Para o bot em modo polling"""
        bot_logger.info("Parando bot...")
        
        if self.application:
            try:
                if self.application.updater and self.application.updater.running:
                    await self.application.updater.stop()
            except Exception as e:
                bot_logger.warning(f"Erro ao parar updater: {e}")
            
            try:
                await self.application.stop()
            except Exception as e:
                bot_logger.warning(f"Erro ao parar aplicação: {e}")
            
            try:
                await self.application.shutdown()
            except Exception as e:
                bot_logger.warning(f"Erro ao fazer shutdown: {e}")
        
        bot_logger.info("Bot parado")
    
    async def set_webhook(self, webhook_url: str):
        """
        Configura webhook para produção
        
        Args:
            webhook_url: URL do webhook
        """
        bot_logger.info(f"Configurando webhook: {webhook_url}")
        
        await self.application.bot.set_webhook(
            url=webhook_url,
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True
        )
        
        # Verificar webhook
        webhook_info = await self.application.bot.get_webhook_info()
        bot_logger.info(f"Webhook configurado: {webhook_info.url}")
        bot_logger.info(f"Updates pendentes: {webhook_info.pending_update_count}")
    
    async def delete_webhook(self):
        """Remove o webhook configurado"""
        bot_logger.info("Removendo webhook...")
        await self.application.bot.delete_webhook(drop_pending_updates=True)
        bot_logger.info("Webhook removido")


# Instância global do bot
telegram_bot = TelegramBot()


async def get_bot_application() -> Application:
    """
    Obtém a aplicação do bot (singleton)
    
    Returns:
        Application do bot
    """
    if not telegram_bot.application:
        telegram_bot.create_application()
    return telegram_bot.application
