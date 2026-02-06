"""
Script de diagnóstico - Teste manual de processamento de NFe
"""
import asyncio
from app.database import AsyncSessionLocal
from app.services.nfe_processor_service import NFeProcessorService
from app.utils.nfe_parser import NFeXMLParser

# XML de exemplo para teste (você pode substituir pelo conteúdo do seu XML)
XML_TESTE = """
Cole aqui o conteúdo do seu arquivo XML de NFe para testar
"""

async def test_manual():
    """Testa o processamento manual de uma NFe"""
    
    print("\n" + "="*60)
    print("🧪 TESTE MANUAL DE PROCESSAMENTO DE NFe")
    print("="*60)
    
    # Teste 1: Parser
    print("\n1️⃣ Testando Parser de XML...")
    try:
        parser = NFeXMLParser()
        
        # Ler arquivo XML de teste
        try:
            with open("teste.xml", "r", encoding="utf-8") as f:
                xml_content = f.read()
                print(f"✅ Arquivo lido: {len(xml_content)} caracteres")
        except FileNotFoundError:
            print("❌ Arquivo teste.xml não encontrado")
            print("\n💡 Crie um arquivo 'teste.xml' com o conteúdo da NFe")
            print("   Ou altere o código para apontar para seu arquivo XML")
            return
        
        print("⏳ Fazendo parse do XML...")
        nfe_data = parser.parse(xml_content)
        
        print("✅ Parse bem-sucedido!")
        print(f"\n📋 Dados extraídos:")
        print(f"   Número: {nfe_data['numero']}/{nfe_data['serie']}")
        print(f"   Emitente: {nfe_data['emitente']['nome']}")
        print(f"   Valor: R$ {nfe_data['valor_total']:,.2f}")
        print(f"   Chave: {nfe_data['chave_acesso']}")
        print(f"   Itens: {len(nfe_data['itens'])}")
        print(f"   Impostos: {len(nfe_data['impostos'])}")
        
    except Exception as e:
        print(f"❌ Erro no parser: {type(e).__name__}")
        print(f"   Mensagem: {str(e)}")
        return
    
    # Teste 2: Salvar no banco
    print("\n2️⃣ Testando salvamento no banco...")
    try:
        async with AsyncSessionLocal() as db:
            processor = NFeProcessorService(db)
            
            print("⏳ Processando e salvando...")
            result = await processor.process_xml(xml_content, telegram_user_id=123456789)
            
            print("✅ NFe salva no banco!")
            print(f"\n📊 Resultado:")
            print(f"   ID no banco: {result['id']}")
            print(f"   Número: {result['numero']}/{result['serie']}")
            print(f"   Total de itens salvos: {result['total_itens']}")
            print(f"   Total de impostos salvos: {result['total_impostos']}")
            
    except Exception as e:
        print(f"❌ Erro ao salvar: {type(e).__name__}")
        print(f"   Mensagem: {str(e)}")
        import traceback
        traceback.print_exc()
        return
    
    print("\n" + "="*60)
    print("✅ TESTE CONCLUÍDO COM SUCESSO!")
    print("="*60)
    print("\n💡 Se o teste manual funcionou, o problema está no bot")
    print("   Verifique:")
    print("   1. Bot está recebendo as mensagens?")
    print("   2. Handler de documentos está registrado?")
    print("   3. Há erros no terminal do bot?")


async def test_bot_handlers():
    """Testa se os handlers estão registrados"""
    print("\n" + "="*60)
    print("🔍 VERIFICANDO HANDLERS DO BOT")
    print("="*60)
    
    from app.bot.bot_config import telegram_bot
    
    # Criar aplicação
    telegram_bot.create_application()
    
    # Listar handlers
    print("\n📋 Handlers registrados:")
    
    for group_id, handlers in telegram_bot.application.handlers.items():
        print(f"\nGrupo {group_id}:")
        for handler in handlers:
            handler_type = type(handler).__name__
            print(f"  • {handler_type}")
            
            # Detalhes específicos
            if hasattr(handler, 'callback'):
                print(f"    Callback: {handler.callback.__name__}")
            if hasattr(handler, 'commands'):
                print(f"    Comandos: {handler.commands}")
    
    print("\n" + "="*60)
    print("✅ Verificação completa!")
    print("="*60)


async def main():
    """Menu principal"""
    print("\n" + "="*60)
    print("🔧 DIAGNÓSTICO DO BOT NFe")
    print("="*60)
    print("\nEscolha uma opção:")
    print("1. Testar processamento manual (precisa de teste.xml)")
    print("2. Verificar handlers registrados")
    print("3. Ambos")
    
    choice = input("\nOpção [1-3]: ").strip()
    
    if choice in ["1", "3"]:
        await test_manual()
    
    if choice in ["2", "3"]:
        await test_bot_handlers()
    
    if choice not in ["1", "2", "3"]:
        print("❌ Opção inválida")


if __name__ == "__main__":
    asyncio.run(main())
