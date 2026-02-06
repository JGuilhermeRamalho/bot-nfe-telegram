"""
Teste simples de conexão com MySQL
"""
import asyncio
from sqlalchemy import text
from app.database import engine
from app.config import settings

async def test():
    print("\n" + "="*60)
    print("🔍 TESTE SIMPLES DE CONEXÃO")
    print("="*60)
    
    print(f"\n📊 Configuração:")
    print(f"   DATABASE_URL: {settings.database_url}")
    
    try:
        print("\n⏳ Tentando conectar...")
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1 as test"))
            value = result.scalar()
            
            if value == 1:
                print("✅ CONEXÃO FUNCIONANDO!")
                
                # Testar banco
                try:
                    result = await conn.execute(text("SELECT DATABASE() as db"))
                    db_name = result.scalar()
                    print(f"✅ Banco conectado: {db_name}")
                except Exception as e:
                    print(f"⚠️  Aviso: {e}")
                
                # Testar versão
                try:
                    result = await conn.execute(text("SELECT VERSION() as version"))
                    version = result.scalar()
                    print(f"✅ MySQL versão: {version}")
                except Exception as e:
                    print(f"⚠️  Aviso: {e}")
                
                return True
                
    except Exception as e:
        print(f"\n❌ ERRO DE CONEXÃO!")
        print(f"   Tipo: {type(e).__name__}")
        print(f"   Mensagem: {str(e)}")
        print(f"\n🔧 VERIFICAR:")
        print("   1. MySQL está rodando?")
        print("   2. Senha 'root123' está correta?")
        print("   3. Banco 'bot_nfe' existe?")
        print(f"\n💡 Para criar o banco, execute:")
        print("   mysql -u root -p")
        print("   CREATE DATABASE bot_nfe CHARACTER SET utf8mb4;")
        return False
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(test())
