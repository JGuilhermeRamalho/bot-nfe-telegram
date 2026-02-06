"""
Script utilitário para gerenciar webhook do Telegram
"""
import asyncio
import sys
from telegram import Bot
from app.config import settings

async def main():
    """Função principal"""
    if len(sys.argv) < 2:
        print("Uso: python webhook_manager.py [comando]")
        print("")
        print("Comandos disponíveis:")
        print("  set <url>    - Configurar webhook com URL")
        print("  delete       - Remover webhook")
        print("  info         - Ver informações do webhook")
        print("  test         - Testar conexão com o bot")
        print("")
        print("Exemplos:")
        print("  python webhook_manager.py set https://meubot.com/telegram/webhook")
        print("  python webhook_manager.py delete")
        print("  python webhook_manager.py info")
        return
    
    command = sys.argv[1].lower()
    bot = Bot(token=settings.telegram_bot_token)
    
    try:
        if command == "set":
            if len(sys.argv) < 3:
                print("❌ Erro: URL do webhook não fornecida")
                print("Uso: python webhook_manager.py set <url>")
                return
            
            url = sys.argv[2]
            print(f"⏳ Configurando webhook: {url}")
            
            await bot.set_webhook(
                url=url,
                secret_token=settings.telegram_webhook_secret,
                drop_pending_updates=True
            )
            
            info = await bot.get_webhook_info()
            print(f"✅ Webhook configurado com sucesso!")
            print(f"   URL: {info.url}")
            print(f"   Updates pendentes: {info.pending_update_count}")
            
        elif command == "delete":
            print("⏳ Removendo webhook...")
            await bot.delete_webhook(drop_pending_updates=True)
            print("✅ Webhook removido com sucesso!")
            print("   Agora você pode usar polling (python run_bot.py)")
            
        elif command == "info":
            print("⏳ Obtendo informações do webhook...")
            info = await bot.get_webhook_info()
            
            print("")
            print("📊 Informações do Webhook:")
            print(f"   URL: {info.url or '(não configurado)'}")
            print(f"   Updates pendentes: {info.pending_update_count}")
            print(f"   Max connections: {info.max_connections}")
            
            if info.ip_address:
                print(f"   IP: {info.ip_address}")
            
            if info.last_error_date:
                print(f"   Último erro: {info.last_error_date}")
                print(f"   Mensagem: {info.last_error_message}")
            else:
                print("   ✅ Sem erros registrados")
            
        elif command == "test":
            print("⏳ Testando conexão com o bot...")
            me = await bot.get_me()
            print(f"✅ Bot conectado com sucesso!")
            print(f"   Nome: {me.first_name}")
            print(f"   Username: @{me.username}")
            print(f"   ID: {me.id}")
            
        else:
            print(f"❌ Comando desconhecido: {command}")
            print("Use: python webhook_manager.py (sem argumentos) para ver ajuda")
    
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        await bot.close()


if __name__ == "__main__":
    asyncio.run(main())
