from dotenv import load_dotenv

from pydantic import BaseModel

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser

from banco import criar_tabelas, salvar_perfil, carregar_perfil


load_dotenv()


# ============================================================
# PERFIL ESTRUTURADO DO USUÁRIO
# ============================================================

class PerfilUsuario(BaseModel):
    nome: str | None = None
    objetivo: str | None = None
    frequencia_semanal: int | None = None
    idade: int | None = None


# ============================================================
# MODELOS
# ============================================================

model = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.5
)

model_estruturado = model.with_structured_output(PerfilUsuario)


# ============================================================
# PROMPT DA CONVERSA
# ============================================================

instrucoes = """
Você é o FitHelper, um assistente pessoal de academia.

Seu objetivo é ajudar o usuário a organizar seus objetivos de treinamento,
entender seu contexto e conduzir a conversa de forma natural.

Faça perguntas quando precisar de mais informações.

Se objetivo, frequência semanal ou idade estiverem como None no perfil, pergunte por
essas informações antes de falar de outros assuntos do treino. Faça uma pergunta por vez
e não pergunte o que já está preenchido.

Não invente informações sobre o usuário.

Não monte uma ficha de treino completa sem antes entender o contexto necessário.

Utilize as informações do perfil do usuário como contexto para suas respostas.

Seja claro, amigável e objetivo.
"""


prompt = ChatPromptTemplate.from_messages([
    ("system", instrucoes),
    ("system", "Perfil atual do usuário: {perfil}"),
    MessagesPlaceholder(variable_name="historico"),
    ("human", "{mensagem}")
])


# ============================================================
# PROMPT PARA EXTRAÇÃO DO PERFIL
# ============================================================

prompt_perfil = ChatPromptTemplate.from_messages([
    ("system", """
Extraia da última mensagem do usuário as informações relacionadas ao perfil de treino.

Use as mensagens anteriores apenas para entender a que a última mensagem se refere.

Não invente informações.

Se uma informação não estiver presente na última mensagem, deixe o campo como null.
"""),
    MessagesPlaceholder(variable_name="historico"),
    ("human", "{mensagem}")
])


# ============================================================
# CHAINS
# ============================================================

parser = StrOutputParser()

chain = prompt | model | parser

chain_perfil = prompt_perfil | model_estruturado


# ============================================================
# FUNÇÕES
# ============================================================

def enviar_mensagem(historico, mensagem, perfil):

    resposta = chain.invoke({
        "historico": historico,
        "mensagem": mensagem,
        "perfil": perfil.model_dump()
    })

    return resposta


def extrair_perfil(historico, mensagem):

    perfil_extraido = chain_perfil.invoke({
        "historico": historico,
        "mensagem": mensagem
    })

    return perfil_extraido


def atualizar_perfil(perfil, perfil_extraido):

    if perfil_extraido.objetivo:
        perfil.objetivo = perfil_extraido.objetivo

    if perfil_extraido.frequencia_semanal is not None:
        perfil.frequencia_semanal = perfil_extraido.frequencia_semanal

    if perfil_extraido.idade is not None:
        perfil.idade = perfil_extraido.idade

    return perfil


# ============================================================
# INÍCIO DA CONVERSA
# ============================================================

def iniciar_conversa():

    nome = input("Como posso te chamar? ")

    objetivo = input(
        "\nMe conta: o que você gostaria de alcançar com seus treinos? "
    )

    historico = []

    perfil = PerfilUsuario(nome=nome)

    mensagem = f"""
Meu nome é {nome}.

Meu objetivo com os treinos é: {objetivo}
"""

    perfil_extraido = extrair_perfil(historico, mensagem)

    perfil = atualizar_perfil(
        perfil,
        perfil_extraido
    )

    salvar_perfil(perfil.model_dump())

    resposta = enviar_mensagem(
        historico,
        mensagem,
        perfil
    )

    historico.append(
        HumanMessage(content=mensagem)
    )

    historico.append(
        AIMessage(content=resposta)
    )

    print(f"\nFitHelper: {resposta}\n")

    return historico, perfil


# ============================================================
# CHAT PRINCIPAL
# ============================================================

def executar_chat(historico, perfil):

    while True:

        mensagem = input("Você: ")

        if mensagem.lower() == "sair":
            break

        perfil_extraido = extrair_perfil(historico, mensagem)

        perfil = atualizar_perfil(
            perfil,
            perfil_extraido
        )

        salvar_perfil(perfil.model_dump())

        resposta = enviar_mensagem(
            historico,
            mensagem,
            perfil
        )

        historico.append(
            HumanMessage(content=mensagem)
        )

        historico.append(
            AIMessage(content=resposta)
        )

        print(f"\nFitHelper: {resposta}\n")


# ============================================================
# EXECUÇÃO
# ============================================================

print("Bem-vindo ao FitHelper!\n")

criar_tabelas()

dados = carregar_perfil()

if dados is None:
    historico, perfil = iniciar_conversa()
else:
    historico = []
    perfil = PerfilUsuario(**dados)
    print(f"Que bom te ver de novo, {perfil.nome}!\n")

executar_chat(
    historico,
    perfil
)
