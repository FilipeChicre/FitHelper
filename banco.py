import sqlite3
from pathlib import Path


# O banco fica na mesma pasta deste arquivo
ARQUIVO_BANCO = Path(__file__).parent / "fithelper.db"


def criar_tabela():

    conexao = sqlite3.connect(ARQUIVO_BANCO)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS perfil (
            id INTEGER PRIMARY KEY,
            nome TEXT,
            objetivo TEXT,
            frequencia_semanal INTEGER,
            idade INTEGER
        )
    """)

    conexao.commit()
    conexao.close()


def salvar_perfil(dados):

    conexao = sqlite3.connect(ARQUIVO_BANCO)

    # id sempre 1: por enquanto o FitHelper tem um único usuário
    conexao.execute(
        """
        INSERT OR REPLACE INTO perfil (id, nome, objetivo, frequencia_semanal, idade)
        VALUES (1, ?, ?, ?, ?)
        """,
        (dados["nome"], dados["objetivo"], dados["frequencia_semanal"], dados["idade"])
    )

    conexao.commit()
    conexao.close()


def carregar_perfil():

    conexao = sqlite3.connect(ARQUIVO_BANCO)

    linha = conexao.execute(
        "SELECT nome, objetivo, frequencia_semanal, idade FROM perfil WHERE id = 1"
    ).fetchone()

    conexao.close()

    if linha is None:
        return None

    return {
        "nome": linha[0],
        "objetivo": linha[1],
        "frequencia_semanal": linha[2],
        "idade": linha[3]
    }
