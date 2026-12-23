from datetime import date

from dotenv import load_dotenv

from pydantic import BaseModel

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from banco import (
    criar_tabelas,
    salvar_perfil,
    carregar_perfil,
    registrar_treino,
    listar_treinos
)
from base_conhecimento import buscar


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

# agente: precisa decidir bem quando usar as tools
# (a OpenAI pede a Responses API para tools neste modelo)
model = ChatOpenAI(
    model="gpt-6.1-terra",
    use_responses_api=True
)

# extração do perfil: tarefa simples, um modelo mais barato basta
model_perfil = ChatOpenAI(
    model="gpt-6-luna",
    use_responses_api=True
)

model_estruturado = model_perfil.with_structured_output(PerfilUsuario)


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

Quando o usuário contar na última mensagem um exercício que já fez, registre com a
ferramenta anotar_treino. Se faltar exercício, séries, repetições ou carga, pergunte antes.
Não registre de novo treinos de mensagens anteriores. Só diga que registrou depois de
usar a ferramenta.

Quando o usuário perguntar sobre treinos que já fez, cargas ou evolução, consulte a
ferramenta consultar_treinos. Responda somente com o que ela devolver.

Para dúvidas sobre quanto, com que frequência e com que intensidade se exercitar,
cuidados na prática e atividade física em condições de saúde, consulte a ferramenta
consultar_base antes de responder. Leia os trechos e use somente os que respondem
à pergunta, citando o guia e a página. Considere a idade de quem a pergunta trata:
pode ser o próprio usuário ou outra pessoa, como um filho.

Se os trechos não responderem, diga que o guia não traz essa informação. Sobre
suplementos, medicamentos, hormônios ou doenças, não complete com conhecimento
próprio: oriente procurar um profissional de saúde. Em outras dúvidas de treino,
pode responder com conhecimento geral, deixando claro que não veio do guia.

Nunca diga o que o guia traz ou não traz sem ter usado consultar_base nesta resposta.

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

Anote somente o que o próprio usuário afirmou sobre si. Nunca use como fonte o que o
assistente disse, a não ser que o usuário confirme na última mensagem.

Perguntas, dúvidas e hipóteses não são informações do perfil. Por exemplo, "posso
treinar todos os dias?" não informa a frequência semanal.

Informações sobre outras pessoas, como filhos, pais ou amigos, não entram no perfil.
Por exemplo, "meu filho tem 10 anos" não informa a idade do usuário.

Não invente informações.

Se uma informação não estiver presente na última mensagem, deixe o campo como null.
"""),
    MessagesPlaceholder(variable_name="historico"),
    ("human", "{mensagem}")
])


# ============================================================
# TOOLS
# ============================================================

@tool
def anotar_treino(exercicio: str, series: int, repeticoes: int, carga_kg: float) -> str:
    """Registra no banco um exercício que o usuário já fez hoje.

    Use somente quando o usuário informar exercício, séries, repetições e carga.
    Para exercícios sem peso, use carga_kg igual a 0.
    """

    registrar_treino(exercicio, series, repeticoes, carga_kg)

    return "Treino registrado."


@tool
def consultar_treinos(exercicio: str = "") -> str:
    """Consulta no banco os treinos que o usuário já registrou, do mais antigo ao mais novo.

    Informe o nome do exercício para filtrar ou deixe vazio para trazer todos.
    """

    treinos = listar_treinos(exercicio)

    if not treinos:
        return "Nenhum treino encontrado."

    linhas = [f"Hoje é {date.today().isoformat()}. Treinos registrados:"]

    for data, nome, series, repeticoes, carga_kg in treinos:
        linhas.append(f"{data}: {nome}, {series}x{repeticoes}, {carga_kg} kg")

    return "\n".join(linhas)


@tool
def consultar_base(busca: str) -> str:
    """Busca orientações no Guia de Atividade Física para a População Brasileira,
    do Ministério da Saúde.

    Use sempre que a pergunta for sobre quanto, com que frequência ou com que
    intensidade se exercitar, se uma pessoa pode fazer atividade física, cuidados na
    prática ou atividade física em condições de saúde, seja para o usuário ou para
    outra pessoa, como um filho.

    Escreva a busca com os termos do guia: "musculação" ou "fortalecimento muscular",
    e não "academia". Inclua a faixa etária: criança, jovem, adulto ou idoso.
    """

    trechos = []

    for chunk, nota in buscar(busca, k=4, rerank=True):
        dados = chunk.metadata
        trechos.append(
            f"[{dados['fonte']}, página {dados['pagina_inicial']}]\n{chunk.page_content}"
        )

    return "\n\n---\n\n".join(trechos)


# ============================================================
# AGENTE E CHAIN DO PERFIL
# ============================================================

agente = create_agent(model, tools=[anotar_treino, consultar_treinos, consultar_base])

chain_perfil = prompt_perfil | model_estruturado


# ============================================================
# FUNÇÕES
# ============================================================

def enviar_mensagem(historico, mensagem, perfil):

    mensagens = prompt.invoke({
        "historico": historico,
        "mensagem": mensagem,
        "perfil": perfil.model_dump()
    }).to_messages()

    resultado = agente.invoke({"messages": mensagens})

    # a última mensagem é a resposta final do agente
    return resultado["messages"][-1].text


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
