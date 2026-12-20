# FitHelper 🏋️

Assistente pessoal de treino em Python que conversa com você, lembra do seu perfil, registra seus treinos e consulta seu histórico. É um agente de IA construído com **LangChain** e **OpenAI**, com os dados salvos em **SQLite**.

## Por que criei o FitHelper

O FitHelper nasceu para colocar em prática o que venho estudando sobre engenharia de agentes, em um assunto que faz parte da minha vida: a saúde.

Quero ter um só lugar para registrar meus treinos, acompanhar minha evolução, consultar minha alimentação e receber boas práticas. A inspiração é o trabalho do personal trainer que me acompanhava: a cada 3 meses, ele avaliava meus resultados e ajustava o treino para os pontos que precisavam melhorar.

O projeto ainda está no começo desse caminho. Abaixo, o que já funciona e o que está planejado.

## O que ele já faz

- Conversa em linguagem natural e pergunta os dados que faltam no perfil.
- Extrai objetivo, frequência semanal e idade das mensagens.
- Lembra do perfil entre uma sessão e outra.
- Registra treinos com data, séries, repetições e carga.
- Consulta os treinos registrados para responder perguntas.

## Exemplo

```text
Você: fiz supino hoje
FitHelper: Quantas séries e repetições você fez, e com qual carga?

Você: 3 séries de 10 com 40 kg
FitHelper: Seu treino de supino foi registrado: 3 séries de 10 repetições com 40 kg.
```

Em outro dia:

```text
Você: quanto levantei no supino da última vez?
FitHelper: No dia 19/12, você fez 3 séries de 10 repetições com 40 kg.
```

As respostas são geradas pelo modelo, então o texto pode variar.

## Como funciona

Cada mensagem passa por duas etapas:

```text
Mensagem do usuário
   │
   ├─ 1. Extração do perfil (chain)
   │     prompt → modelo com saída estruturada → PerfilUsuario → SQLite
   │
   └─ 2. Resposta (agente)
         modelo ⇄ tools → resposta
                   ├─ anotar_treino      grava no SQLite
                   └─ consultar_treinos  lê do SQLite
```

- **A extração é uma chain**, porque segue sempre os mesmos passos.
- **A resposta é um agente**, porque o modelo decide se responde direto, pede mais informações ou usa uma tool.

## Problemas encontrados e como resolvi

| Problema | Causa | Solução |
|---|---|---|
| O objetivo sumia do perfil durante a conversa | A extração devolvia texto vazio, e o código só ignorava `None` | Só atualizar o objetivo quando há conteúdo |
| Responder `30` à pergunta sobre idade mudava a frequência para 30 treinos por semana | A extração recebia só a última mensagem, sem a pergunta | Enviar também o histórico da conversa |
| O objetivo mudou para um termo que eu nunca usei | Provavelmente, a extração copiou uma fala do próprio assistente | Instruir a anotar só o que o usuário afirmou ou confirmou |

Nos três casos, a conversa parecia normal na tela. Os erros só apareceram quando olhei o perfil salvo.

## Limitações atuais

- Atende um único usuário.
- O histórico da conversa não é salvo, só o perfil e os treinos.
- Não permite corrigir um treino nem registrar em uma data passada.
- Os testes são manuais, ainda sem avaliação automática.
- As orientações vêm do conhecimento geral do modelo e não substituem um profissional de saúde.

## Próximos passos

- [ ] **RAG:** responder com base em uma fonte confiável de exercícios e orientações
- [ ] **Avaliação automática:** transformar os erros encontrados em casos de teste
- [ ] **Evolução:** registrar medidas e comparar períodos
- [ ] **Reavaliação periódica:** propor ajustes no treino a partir do histórico
- [ ] **Alimentação:** registrar e consultar, com um agente de nutrição

## Como executar

1. Clone o projeto:

   ```bash
   git clone <URL_DO_REPOSITORIO>
   cd FitHelper
   ```

2. Crie e ative o ambiente virtual:

   ```bash
   python -m venv .venv

   # Windows (PowerShell)
   .\.venv\Scripts\Activate.ps1

   # Linux e macOS
   source .venv/bin/activate
   ```

3. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

4. Crie um arquivo `.env` na raiz do projeto com a sua chave da OpenAI:

   ```env
   OPENAI_API_KEY=sua_chave_aqui
   ```

5. Execute:

   ```bash
   python main.py
   ```

Para encerrar a conversa, digite `sair`.

## Estrutura

```text
FitHelper/
├── main.py            conversa, agente, tools e extração do perfil
├── banco.py           leitura e gravação no SQLite
└── requirements.txt   dependências
```

O banco `fithelper.db` é criado na primeira execução. Ele e o `.env` ficam só no seu computador, fora do Git. As mensagens, o perfil e os treinos consultados são enviados à OpenAI para gerar as respostas.

## Autor

Projeto pessoal de **Filipe Chicre**, parte dos meus estudos em engenharia de agentes de IA.
