import re
from pathlib import Path

from dotenv import load_dotenv

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter
)


load_dotenv()


ARQUIVO_GUIA = Path(__file__).parent / "base" / "guia_atividade_fisica.md"

# banco vetorial salvo, para não gerar os embeddings a cada execução
ARQUIVO_VETORES = Path(__file__).parent / "base" / "vetores.json"

FONTE = "Guia de Atividade Física para a População Brasileira (Ministério da Saúde, 2021)"

# encontra as marcas de página, ex.: <!-- pagina 24 -->
MARCA_PAGINA = re.compile(r"<!-- pagina (\d+) -->")


def criar_chunks():

    texto = ARQUIVO_GUIA.read_text(encoding="utf-8")

    # 1. corta por capítulo (#) e seção (##)
    divisor_titulos = MarkdownHeaderTextSplitter([
        ("#", "capitulo"),
        ("##", "secao")
    ])

    # 2. divide por tamanho as seções que ficarem grandes
    divisor_tamanho = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        add_start_index=True
    )

    chunks = []
    pagina_atual = None

    for secao in divisor_titulos.split_text(texto):

        marcas = list(MARCA_PAGINA.finditer(secao.page_content))

        # antes do primeiro capítulo só há o cabeçalho com fonte e licença
        if "capitulo" in secao.metadata:

            for parte in divisor_tamanho.split_documents([secao]):

                inicio = parte.metadata["start_index"]
                fim = inicio + len(parte.page_content)

                chunk = montar_chunk(
                    parte,
                    descobrir_pagina(marcas, inicio, pagina_atual),
                    descobrir_pagina(marcas, fim, pagina_atual)
                )

                if chunk is not None:
                    chunks.append(chunk)

        # a próxima seção começa na página em que esta terminou
        if marcas:
            pagina_atual = int(marcas[-1].group(1))

    return chunks


def descobrir_pagina(marcas, posicao, pagina):

    # a página é a da última marca que aparece até a posição
    for marca in marcas:
        if marca.start() <= posicao:
            pagina = int(marca.group(1))

    return pagina


def montar_chunk(parte, pagina_inicial, pagina_final):

    conteudo = MARCA_PAGINA.sub("", parte.page_content).strip()

    if not conteudo:
        return None

    capitulo = parte.metadata["capitulo"]
    secao = parte.metadata.get("secao", "INTRODUÇÃO")

    # 3. o capítulo e a seção vão junto do texto, para a busca também usá-los
    return Document(
        page_content=f"Capítulo: {capitulo}\nSeção: {secao}\n\n{conteudo}",
        metadata={
            "fonte": FONTE,
            "capitulo": capitulo,
            "secao": secao,
            "pagina_inicial": pagina_inicial,
            "pagina_final": pagina_final
        }
    )


def carregar_banco_vetorial():

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    # usa os vetores salvos, a menos que o guia tenha mudado depois deles
    if (
        ARQUIVO_VETORES.exists()
        and ARQUIVO_VETORES.stat().st_mtime >= ARQUIVO_GUIA.stat().st_mtime
    ):
        return InMemoryVectorStore.load(str(ARQUIVO_VETORES), embeddings)

    banco_vetorial = InMemoryVectorStore(embeddings)
    banco_vetorial.add_documents(criar_chunks())
    banco_vetorial.dump(str(ARQUIVO_VETORES))

    return banco_vetorial


def buscar(pergunta, k=3):

    # devolve pares (chunk, nota); quanto maior a nota, mais parecido
    return carregar_banco_vetorial().similarity_search_with_score(pergunta, k=k)


if __name__ == "__main__":

    pergunta = input("Pergunta: ")

    for chunk, nota in buscar(pergunta):
        print(f"\nNota: {nota:.2f} | Página: {chunk.metadata['pagina_inicial']}")
        print(chunk.page_content)
        print("-" * 60)
