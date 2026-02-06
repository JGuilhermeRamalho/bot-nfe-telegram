"""Testar funcionalidade de listar"""
import asyncio
from app.database import AsyncSessionLocal
from sqlalchemy.future import select
from app.models.db_models import NotaFiscal

async def test_listar(user_id):
    """Testar query de listagem"""
    print(f"\n=== Testando listagem para user_id: {user_id} ===\n")
    
    async with AsyncSessionLocal() as db:
        # Query exata do handler
        result = await db.execute(
            select(NotaFiscal)
            .where(NotaFiscal.telegram_user_id == user_id)
            .order_by(NotaFiscal.data_emissao.desc())
            .limit(10)
        )
        notas = result.scalars().all()
        
        print(f"Encontradas {len(notas)} NFes")
        
        if notas:
            for idx, nota in enumerate(notas, 1):
                print(f"\n{idx}. NFe {nota.numero}/{nota.serie}")
                print(f"   Emitente: {nota.nome_emitente}")
                print(f"   Data: {nota.data_emissao}")
                print(f"   Valor: R$ {nota.valor_total}")
                print(f"   Chave: {nota.chave_acesso[:20]}...")
        else:
            print("Nenhuma NFe encontrada!")

if __name__ == "__main__":
    # Testar com o user_id que está no banco
    asyncio.run(test_listar(5504125762))
    
    # Testar com um user_id diferente
    print("\n" + "="*60)
    asyncio.run(test_listar(12345))
