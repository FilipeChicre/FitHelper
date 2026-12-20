import sqlite3
from datetime import date
from pathlib import Path


# O banco fica na mesma pasta deste arquivo
ARQUIVO_BANCO = Path(__file__).parent / "fithelper.db"


def criar_tabelas():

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

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS treinos (
            id INTEGER PRIMARY KEY,
            data TEXT NOT NULL,
            exercicio TEXT NOT NULL,
            series INTEGER NOT NULL,
            repeticoes INTEGER NOT NULL,
            carga_kg REAL NOT NULL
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


def registrar_treino(exercicio, series, repeticoes, carga_kg):

    # formato ano-mês-dia, ex.: 2026-12-19
    hoje = date.today().isoformat()

    conexao = sqlite3.connect(ARQUIVO_BANCO)

    conexao.execute(
        """
        INSERT INTO treinos (data, exercicio, series, repeticoes, carga_kg)
        VALUES (?, ?, ?, ?, ?)
        """,
        (hoje, exercicio.strip().lower(), series, repeticoes, carga_kg)
    )

    conexao.commit()
    conexao.close()


def listar_treinos(exercicio=""):

    # busca por parte do nome: "supino" também acha "supino reto"; vazio traz todos

    conexao = sqlite3.connect(ARQUIVO_BANCO)

    linhas = conexao.execute(
        """
        SELECT data, exercicio, series, repeticoes, carga_kg
        FROM treinos
        WHERE exercicio LIKE '%' || ? || '%'
        ORDER BY data, id
        """,
        (exercicio.strip().lower(),)
    ).fetchall()

    conexao.close()

    return linhas
