# FitHelper 🏋️

Assistente pessoal de academia desenvolvido em Python com **LangChain** e **OpenAI**, criado como projeto prático de estudo sobre aplicações com Large Language Models (LLMs).

O FitHelper utiliza uma conversa natural para entender o contexto do usuário e transformar algumas informações da conversa em **dados estruturados**, que podem ser utilizados internamente pela aplicação.

## 🎯 Objetivo

O objetivo do projeto é colocar em prática conceitos estudados durante um curso de **LangChain e Python**, construindo uma aplicação simples e pessoal baseada em LLM.

O projeto busca demonstrar como uma aplicação pode:

- conversar naturalmente com o usuário;
- manter o histórico da conversa;
- extrair informações estruturadas de mensagens;
- manter um perfil do usuário;
- utilizar essas informações como contexto para novas respostas.

## 🧠 Conceitos utilizados

Durante o desenvolvimento foram utilizados os seguintes conceitos:

- Python
- OpenAI API
- LangChain
- `ChatOpenAI`
- `ChatPromptTemplate`
- `MessagesPlaceholder`
- `HumanMessage`
- `AIMessage`
- Chains com `|`
- `StrOutputParser`
- Structured Output
- Pydantic
- Histórico de conversação
- Variáveis de ambiente

## 🏗️ Arquitetura

O FitHelper possui duas principais chains.

### Chain de conversa

Responsável pela interação natural com o usuário.

```text
Usuário
   ↓
ChatPromptTemplate
   ↓
ChatOpenAI
   ↓
StrOutputParser
   ↓
Resposta em texto
```

### Chain de perfil

Responsável por transformar informações da linguagem natural em dados estruturados.

```text
Mensagem do usuário
        ↓
ChatPromptTemplate
        ↓
ChatOpenAI
        ↓
Structured Output
        ↓
PerfilUsuario
```

O perfil atualmente possui:

```text
PerfilUsuario
├── objetivo
└── frequencia_semanal
```

## 💬 Exemplo

O usuário pode informar:

```text
Quero ganhar massa muscular e consigo treinar 4 vezes por semana.
```

A aplicação pode transformar essa informação em um objeto estruturado:

```text
objetivo = "ganhar massa muscular"
frequencia_semanal = 4
```

Essas informações podem então ser utilizadas pela aplicação como contexto para as próximas respostas.

## 📂 Estrutura do projeto

```text
FitHelper/
├── .gitignore
├── main.py
├── requirements.txt
├── README.md
├── .env
└── .venv/
```

Os arquivos `.env` e `.venv/` não são versionados no GitHub.

## ⚙️ Configuração

### 1. Clonar o projeto

```bash
git clone <URL_DO_REPOSITORIO>
cd FitHelper
```

### 2. Criar o ambiente virtual

```bash
python -m venv .venv
```

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar a variável de ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
OPENAI_API_KEY=sua_chave_aqui
```

> A chave da API não deve ser compartilhada ou versionada no GitHub.

### 5. Executar

```bash
python main.py
```

No Windows, também é possível executar diretamente pelo ambiente virtual:

```powershell
.\.venv\Scripts\python.exe main.py
```

## 📚 Aprendizados

O projeto foi desenvolvido com foco no entendimento prático de como uma aplicação Python pode utilizar um LLM através do LangChain.

Um dos principais aprendizados foi diferenciar:

**Conversa**

```text
LLM → resposta em linguagem natural
```

de:

**Informação estruturada**

```text
LLM → dados estruturados → aplicação
```

Essa separação permite que o modelo seja utilizado tanto para comunicação com o usuário quanto para extração de informações que podem ser utilizadas pela lógica da aplicação.

## 🚧 Próximos passos

Este projeto representa uma primeira versão do FitHelper.

Possíveis evoluções futuras:

- persistência do perfil do usuário;
- armazenamento das informações em banco de dados;
- maior quantidade de informações no perfil;
- histórico persistente entre sessões;
- evolução da arquitetura da aplicação;
- utilização de Tools e Agents em uma etapa posterior de estudos.

## 👨‍💻 Projeto

Projeto pessoal desenvolvido por **Filipe Borges** como parte dos estudos em:

- Python
- Data & Analytics
- LangChain
- LLMs
- AI Engineering