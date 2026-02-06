"""Verificar valores de status no banco"""
import asyncio
from sqlalchemy import text
from app.database import AsyncSessionLocal

async def check():
    async with AsyncSessionLocal() as db:
        result = await db.execute(text('SELECT DISTINCT status FROM notas_fiscais'))
        rows = result.fetchall()
        print('Valores de status no banco:')
        for row in rows:
            print(f'  - "{row[0]}"')

asyncio.run(check())
