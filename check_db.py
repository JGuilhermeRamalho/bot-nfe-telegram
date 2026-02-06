"""Script para verificar NFes no banco"""
import asyncio
from app.database import AsyncSessionLocal
from sqlalchemy import text
from app.models.db_models import NotaFiscal

async def check():
    async with AsyncSessionLocal() as db:
        # Contar NFes
        result = await db.execute(text('SELECT COUNT(*) FROM notas_fiscais'))
        count = result.scalar()
        print(f'Total de NFes no banco: {count}')
        
        # Listar primeiras 5
        result2 = await db.execute(
            text('SELECT id, numero, serie, nome_emitente, telegram_user_id, data_emissao FROM notas_fiscais LIMIT 5')
        )
        rows = result2.fetchall()
        print('\nPrimeiras 5 NFes:')
        for row in rows:
            print(f'  ID: {row[0]}, Número: {row[1]}, Série: {row[2]}, Emitente: {row[3]}, User ID: {row[4]}, Data: {row[5]}')

if __name__ == "__main__":
    asyncio.run(check())
