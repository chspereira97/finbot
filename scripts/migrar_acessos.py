"""
scripts/migrar_acessos.py - Migra as chaves existentes para a nova estrutura
"""

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import AsyncSessionLocal, Usuario, AcessoGrupo
from sqlalchemy import select, text


async def migrar_acessos():
    """Migra as chaves existentes para a nova tabela AcessoGrupo"""
    async with AsyncSessionLocal() as session:
        # Busca todos os usuários que têm chaves
        stmt = select(Usuario).where(
            Usuario.chave_login.isnot(None),
            Usuario.chave_senha.isnot(None)
        )
        result = await session.execute(stmt)
        usuarios = result.scalars().all()

        if not usuarios:
            print("📭 Nenhum usuário com chaves para migrar.")
            return

        print(f"📊 Encontrados {len(usuarios)} usuários com chaves")

        migrados = 0
        for usuario in usuarios:
            # Verifica se já existe acesso para este usuário/grupo
            stmt = select(AcessoGrupo).where(
                AcessoGrupo.usuario_id == usuario.id,
                AcessoGrupo.grupo_id == usuario.grupo_id
            )
            result = await session.execute(stmt)
            acesso_existente = result.scalar_one_or_none()

            if acesso_existente:
                print(f"⏭️  Usuário {usuario.telefone} já tem acesso para o grupo {usuario.grupo_id}")
                continue

            # Cria acesso para o grupo atual do usuário
            acesso = AcessoGrupo(
                usuario_id=usuario.id,
                grupo_id=usuario.grupo_id,
                chave_login=usuario.chave_login,
                chave_senha=usuario.chave_senha
            )
            session.add(acesso)
            migrados += 1
            print(f"✅ Migrado: {usuario.telefone} -> grupo {usuario.grupo_id}")

        await session.commit()
        print(f"\n✅ Migrados {migrados} acessos com sucesso!")


if __name__ == "__main__":
    print("🔄 Migrando acessos para a nova estrutura...")
    asyncio.run(migrar_acessos())
