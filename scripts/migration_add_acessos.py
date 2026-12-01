"""
scripts/migration_add_acessos.py - Cria a tabela acessos_grupos
"""

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from database import engine


async def criar_tabela_acessos():
    """Cria a tabela acessos_grupos no banco"""
    async with engine.begin() as conn:
        # Verifica se a tabela já existe
        result = await conn.execute(text(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='acessos_grupos'"
        ))
        if result.first():
            print("⚠️  Tabela 'acessos_grupos' já existe!")
            return
        
        # Cria a tabela
        await conn.execute(text("""
            CREATE TABLE acessos_grupos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER NOT NULL,
                grupo_id VARCHAR NOT NULL,
                chave_login VARCHAR NOT NULL,
                chave_senha VARCHAR NOT NULL,
                criado_em DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
                UNIQUE (usuario_id, grupo_id)
            )
        """))
        print("✅ Tabela 'acessos_grupos' criada com sucesso!")


if __name__ == "__main__":
    print("🔄 Criando tabela acessos_grupos...")
    asyncio.run(criar_tabela_acessos())
