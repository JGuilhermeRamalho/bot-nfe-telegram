"""
Script para testar a conexão com o banco de dados MySQL
"""
import asyncio
import sys
from sqlalchemy import text
from app.database import engine, AsyncSessionLocal
from app.config import settings
import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def test_connection():
    """Testa a conexão básica com o banco de dados"""
    print("\n" + "="*60)
    print("🔍 TESTE DE CONEXÃO COM BANCO DE DADOS")
    print("="*60)
    
    try:
        print(f"\n📊 Database URL: {settings.database_url.split('@')[1]}")  # Não mostrar senha
        print("\n⏳ Conectando ao banco de dados...")
        
        async with engine.connect() as conn:
            # Testar query simples
            result = await conn.execute(text("SELECT 1 as test"))
            test_value = result.scalar()
            
            if test_value == 1:
                print("✅ Conexão com banco de dados bem-sucedida!")
                return True
            else:
                print("❌ Conexão retornou valor inesperado")
                return False
                
    except Exception as e:
        print(f"❌ Erro ao conectar com banco de dados:")
        print(f"   {type(e).__name__}: {str(e)}")
        return False


async def test_database_info():
    """Obtém informações sobre o banco de dados"""
    print("\n" + "="*60)
    print("📋 INFORMAÇÕES DO BANCO DE DADOS")
    print("="*60)
    
    try:
        async with engine.connect() as conn:
            # Nome do banco
            result = await conn.execute(text("SELECT DATABASE() as db_name"))
            db_name = result.scalar()
            print(f"\n🗄️  Banco: {db_name}")
            
            # Versão do MySQL
            result = await conn.execute(text("SELECT VERSION() as version"))
            version = result.scalar()
            print(f"🔧 Versão MySQL: {version}")
            
            # Usuário conectado
            result = await conn.execute(text("SELECT USER() as user"))
            user = result.scalar()
            print(f"👤 Usuário: {user}")
            
            return True
            
    except Exception as e:
        print(f"❌ Erro ao obter informações:")
        print(f"   {type(e).__name__}: {str(e)}")
        return False


async def test_tables():
    """Lista as tabelas existentes no banco"""
    print("\n" + "="*60)
    print("📑 TABELAS DO BANCO DE DADOS")
    print("="*60)
    
    try:
        async with engine.connect() as conn:
            # Listar tabelas
            result = await conn.execute(text(
                "SELECT TABLE_NAME, TABLE_ROWS, "
                "ROUND((DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024, 2) AS size_mb "
                "FROM information_schema.TABLES "
                "WHERE TABLE_SCHEMA = DATABASE() "
                "ORDER BY TABLE_NAME"
            ))
            
            tables = result.fetchall()
            
            if not tables:
                print("\n⚠️  Nenhuma tabela encontrada no banco de dados")
                print("💡 Execute o schema.sql para criar as tabelas:")
                print("   mysql -u root -p bot_nfe < database/schema.sql")
                return False
            
            print(f"\n✅ {len(tables)} tabela(s) encontrada(s):\n")
            print(f"{'Tabela':<30} {'Registros':<15} {'Tamanho (MB)':<15}")
            print("-" * 60)
            
            for table in tables:
                table_name = table[0]
                row_count = table[1] or 0
                size_mb = table[2] or 0.00
                print(f"{table_name:<30} {row_count:<15} {size_mb:<15}")
            
            return True
            
    except Exception as e:
        print(f"❌ Erro ao listar tabelas:")
        print(f"   {type(e).__name__}: {str(e)}")
        return False


async def test_nfe_data():
    """Testa consulta nas tabelas de NFe"""
    print("\n" + "="*60)
    print("📊 ESTATÍSTICAS DE NFes")
    print("="*60)
    
    try:
        async with AsyncSessionLocal() as session:
            # Contar NFes
            result = await session.execute(text("SELECT COUNT(*) FROM notas_fiscais"))
            total_nfes = result.scalar() or 0
            
            print(f"\n📄 Total de NFes: {total_nfes}")
            
            if total_nfes > 0:
                # Valor total
                result = await session.execute(text(
                    "SELECT SUM(valor_total) FROM notas_fiscais"
                ))
                total_valor = result.scalar() or 0
                print(f"💰 Valor Total: R$ {float(total_valor):,.2f}")
                
                # NFe mais recente
                result = await session.execute(text(
                    "SELECT numero, serie, nome_emitente, valor_total, data_emissao "
                    "FROM notas_fiscais "
                    "ORDER BY data_emissao DESC LIMIT 1"
                ))
                nfe_recente = result.fetchone()
                
                if nfe_recente:
                    print(f"\n📋 NFe mais recente:")
                    print(f"   Número: {nfe_recente[0]}/{nfe_recente[1]}")
                    print(f"   Emitente: {nfe_recente[2]}")
                    print(f"   Valor: R$ {float(nfe_recente[3]):,.2f}")
                    print(f"   Data: {nfe_recente[4]}")
                
                # Contar itens
                result = await session.execute(text("SELECT COUNT(*) FROM itens_nota"))
                total_itens = result.scalar() or 0
                print(f"\n📦 Total de Itens: {total_itens}")
                
                # Contar impostos
                result = await session.execute(text("SELECT COUNT(*) FROM impostos_nota"))
                total_impostos = result.scalar() or 0
                print(f"💵 Total de Impostos: {total_impostos}")
                
            else:
                print("⚠️  Nenhuma NFe cadastrada ainda")
                print("💡 Envie arquivos XML de NFe pelo bot do Telegram")
            
            return True
            
    except Exception as e:
        print(f"❌ Erro ao consultar dados:")
        print(f"   {type(e).__name__}: {str(e)}")
        return False


async def run_all_tests():
    """Executa todos os testes"""
    print("\n" + "="*60)
    print("🚀 INICIANDO TESTES DE BANCO DE DADOS")
    print("="*60)
    
    results = {
        'connection': False,
        'info': False,
        'tables': False,
        'data': False
    }
    
    # Teste 1: Conexão
    results['connection'] = await test_connection()
    
    if not results['connection']:
        print("\n❌ Falha na conexão. Verifique:")
        print("   1. MySQL está rodando?")
        print("   2. Credenciais no .env estão corretas?")
        print("   3. Banco de dados 'bot_nfe' existe?")
        return
    
    # Teste 2: Informações do banco
    results['info'] = await test_database_info()
    
    # Teste 3: Tabelas
    results['tables'] = await test_tables()
    
    # Teste 4: Dados (se houver tabelas)
    if results['tables']:
        results['data'] = await test_nfe_data()
    
    # Resumo final
    print("\n" + "="*60)
    print("📊 RESUMO DOS TESTES")
    print("="*60)
    
    tests = [
        ("Conexão com banco", results['connection']),
        ("Informações do banco", results['info']),
        ("Verificação de tabelas", results['tables']),
        ("Consulta de dados", results['data'])
    ]
    
    print()
    for test_name, result in tests:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"{test_name:<30} {status}")
    
    # Conclusão
    all_passed = all(results.values())
    print("\n" + "="*60)
    
    if all_passed:
        print("✅ TODOS OS TESTES PASSARAM COM SUCESSO!")
        print("="*60)
        print("\n🎉 Seu banco de dados está funcionando perfeitamente!")
        print("💡 Você pode usar o bot normalmente agora.\n")
    else:
        print("⚠️  ALGUNS TESTES FALHARAM")
        print("="*60)
        print("\n🔧 Verifique os erros acima e corrija antes de usar o bot.\n")
    
    # Fechar conexões
    await engine.dispose()


def main():
    """Função principal"""
    try:
        asyncio.run(run_all_tests())
    except KeyboardInterrupt:
        print("\n\n⚠️  Testes interrompidos pelo usuário")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
