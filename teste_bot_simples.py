"""
Script para testar se o bot está recebendo mensagens
"""
import asyncio
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from app.config import settings

# Flag para verificar se recebeu mensagem
mensagem_recebida = False

async def test_any_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler de teste que captura QUALQUER mensagem"""
    global mensagem_recebida
    mensagem_recebida = True
    
    user = update.effective_user
    
    print("\n" + "="*60)
    print("✅ MENSAGEM RECEBIDA!")
    print("="*60)
    print(f"👤 Usuário: {user.first_name} (@{user.username})")
    print(f"🆔 User ID: {user.id}")
    
    if update.message.text:
        print(f"💬 Texto: {update.message.text}")
    
    if update.message.document:
        doc = update.message.document
        print(f"📎 Documento recebido!")
        print(f"   Nome: {doc.file_name}")
        print(f"   Tamanho: {doc.file_size} bytes")
        print(f"   Tipo: {doc.mime_type}")
        print(f"   ID: {doc.file_id}")
    
    if update.message.photo:
        print(f"🖼️ Foto recebida!")
    
    print("="*60)
    
    # Responder ao usuário
    await update.message.reply_text(
        "✅ Bot está funcionando!\n"
        f"Recebi sua mensagem: {update.message.text or 'arquivo'}"
    )

async def main():
    print("\n" + "="*60)
    print("🔍 TESTE DE RECEPÇÃO DE MENSAGENS")
    print("="*60)
    print(f"\n📡 Token: {settings.telegram_bot_token[:20]}...")
    print("\n⏳ Iniciando bot de teste...")
    print("\n💡 INSTRUÇÕES:")
    print("   1. Abra o Telegram")
    print("   2. Envie QUALQUER mensagem para o bot")
    print("   3. Ou envie um arquivo")
    print("   4. Observe se aparece 'MENSAGEM RECEBIDA' aqui")
    print("\n🛑 Pressione Ctrl+C para parar\n")
    print("="*60)
    
    # Criar aplicação simples
    app = Application.builder().token(settings.telegram_bot_token).build()
    
    # Adicionar handler que captura TUDO
    app.add_handler(MessageHandler(filters.ALL, test_any_message))
    
    # Iniciar polling
    await app.initialize()
    await app.start()
    await app.updater.start_polling(drop_pending_updates=True)
    
    print("\n✅ Bot de teste rodando!")
    print("📨 Aguardando mensagens...\n")
    
    try:
        # Aguardar indefinidamente
        stop_event = asyncio.Event()
        await stop_event.wait()
    except KeyboardInterrupt:
        print("\n\n🛑 Parando bot de teste...")
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()
        
        if mensagem_recebida:
            print("\n✅ Bot está FUNCIONANDO corretamente!")
            print("   O problema pode estar no handler de documentos")
        else:
            print("\n❌ Bot NÃO recebeu mensagens!")
            print("   Possíveis problemas:")
            print("   1. Token errado")
            print("   2. Bot bloqueado")
            print("   3. Problemas de rede")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Teste interrompido")
