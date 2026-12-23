import re
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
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

# com rerank, quantos trechos a busca traz para o juiz reordenar
CANDIDATOS = 20

PROMPT_JUIZ = """Você avalia trechos do Guia de Atividade Física do Ministério da Saúde.
Dê a cada trecho uma nota de 0 a 10: o quanto ele ajuda a responder a pergunta.

Regras:
- Nota alta só se o trecho responde à pergunta. Falar do mesmo assunto ou ter
  as mesmas palavras não basta. Exemplo: citar o Programa Academia da Saúde
  não responde se alguém pode ir à academia.
- A faixa etária do trecho tem que combinar com a da pessoa da pergunta.
  Exemplo: para alguém de 10 anos, um trecho sobre crianças de até 5 anos
  não serve.
- Se nenhum trecho responde, dê nota baixa a todos.
- Avalie todos os trechos, usando o número de cada um. Não responda à pergunta."""


# formato da resposta do juiz: uma nota para cada trecho
class NotaTrecho(BaseModel):
    trecho: int = Field(description="número do trecho")
    nota: int = Field(description="de 0 a 10: o quanto o trecho ajuda a responder a pergunta")


class Notas(BaseModel):
    notas: list[NotaTrecho]


juiz = ChatOpenAI(model="gpt-6-luna", use_responses_api=True).with_structured_output(Notas)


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


def buscar(pergunta, k=3, rerank=False):

    banco_vetorial = carregar_banco_vetorial()

    # devolve pares (chunk, nota); quanto maior a nota, mais parecido
    if not rerank:
        return banco_vetorial.similarity_search_with_score(pergunta, k=k)

    # com rerank: traz mais trechos e deixa o juiz escolher os k melhores
    candidatos = banco_vetorial.similarity_search_with_score(pergunta, k=CANDIDATOS)

    return reordenar(pergunta, candidatos, k)


def reordenar(pergunta, resultados, k):

    trechos = "\n\n".join(
        f"Trecho {numero}:\n{chunk.page_content}"
        for numero, (chunk, nota) in enumerate(resultados, start=1)
    )

    resposta = juiz.invoke([
        ("system", PROMPT_JUIZ),
        ("human", f"Pergunta: {pergunta}\n\n{trechos}")
    ])

    # trecho que o juiz esquecer de avaliar fica com nota 0
    nota_do_trecho = {item.trecho: item.nota for item in resposta.notas}

    reordenados = [
        (chunk, nota_do_trecho.get(numero, 0))
        for numero, (chunk, nota) in enumerate(resultados, start=1)
    ]

    # em empate, fica na frente quem a busca por embeddings achou primeiro
    reordenados.sort(key=lambda par: par[1], reverse=True)

    return reordenados[:k]


if __name__ == "__main__":

    pergunta = input("Pergunta: ")

    for chunk, nota in buscar(pergunta):
        print(f"\nNota: {nota:.2f} | Página: {chunk.metadata['pagina_inicial']}")
        print(chunk.page_content)
        print("-" * 60)
