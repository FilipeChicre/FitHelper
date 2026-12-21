# FitHelper 🏋️

Assistente pessoal de treino em Python que conversa com você, lembra do seu perfil, registra seus treinos, consulta seu histórico e responde dúvidas com base em um guia oficial do Ministério da Saúde. É um agente de IA construído com **LangChain** e **OpenAI**, com os dados salvos em **SQLite** e uma base de conhecimento consultada por **RAG**.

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
- Responde dúvidas sobre atividade física com base no *Guia de Atividade Física para a População Brasileira*, citando a página, e avisa quando o guia não traz a informação.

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

Uma dúvida respondida com o guia:

```text
Você: quantos dias tenho que treinar para ganhar massa?
FitHelper: O Guia de Atividade Física para a População Brasileira recomenda que adultos
façam atividades de fortalecimento, como musculação, em pelo menos 2 dias por semana
(Ministério da Saúde, p. 25). Essa é uma recomendação geral de saúde; o trecho não
especifica o número ideal de dias para ganhar massa.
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
                   ├─ consultar_treinos  lê do SQLite
                   └─ consultar_base     busca trechos do guia (RAG)
```

- **A extração é uma chain**, porque segue sempre os mesmos passos.
- **A resposta é um agente**, porque o modelo decide se responde direto, pede mais informações ou usa uma tool.

Modelos: o agente usa o `gpt-6.1-terra`, um modelo intermediário, e a extração do perfil usa o `gpt-6-luna`, mais barato, porque a tarefa é simples.

## Base de conhecimento (RAG)

O agente consulta o *Guia de Atividade Física para a População Brasileira* antes de responder dúvidas sobre o tema.

```text
PDF → Docling → texto em Markdown, revisado → chunks por capítulo e seção
    → embeddings (text-embedding-3-small) → banco vetorial (InMemoryVectorStore)
```

- **Conversão revisada:** o PDF foi convertido com o Docling uma única vez e o texto foi revisado antes de virar vetores.
- **Chunks por título:** o texto é cortado primeiro por capítulo e seção e depois por tamanho. Cada chunk leva o capítulo, a seção e a página, porque o mesmo título se repete em capítulos de idades diferentes.
- **Busca como tool:** o agente decide quando buscar, escreve a busca com os termos do guia e pode buscar de novo se a primeira não bastar.
- **Fonte citada:** a resposta informa a página. Se os trechos não respondem, o agente diz que o guia não traz a informação. Em temas de saúde, orienta procurar um profissional.

## Problemas encontrados e como resolvi

| Problema | Causa | Solução |
|---|---|---|
| O objetivo sumia do perfil durante a conversa | A extração devolvia texto vazio, e o código só ignorava `None` | Só atualizar o objetivo quando há conteúdo |
| Responder `30` à pergunta sobre idade mudava a frequência para 30 treinos por semana | A extração recebia só a última mensagem, sem a pergunta | Enviar também o histórico da conversa |
| O objetivo mudou para um termo que eu nunca usei | Provavelmente, a extração copiou uma fala do próprio assistente | Instruir a anotar só o que o usuário afirmou ou confirmou |
| Perguntar sobre "academia" trazia trechos errados do guia | No guia, "academia" quase sempre é o *Programa Academia da Saúde* | Orientar o agente a buscar com os termos do guia, como "musculação" |
| Depois de perguntar sobre meu filho de 10 anos, o perfil passou a dizer que eu tinha 10 anos | A extração anotava informações de outras pessoas e tratava perguntas como afirmações | Instruir a anotar só afirmações do usuário sobre ele mesmo |
| O assistente dizia "o guia não traz essa informação" sem ter consultado o guia | O modelo anterior (`gpt-4o-mini`) quase não usava a tool de busca | Trocar o modelo do agente e proibir afirmações sobre o guia sem consulta |

Na maioria dos casos, a conversa parecia normal na tela. Os erros só apareceram quando olhei o perfil salvo.

## Limitações atuais

- Atende um único usuário.
- O histórico da conversa não é salvo, só o perfil e os treinos.
- Não permite corrigir um treino nem registrar em uma data passada.
- Os testes são manuais, ainda sem avaliação automática.
- A base de conhecimento tem um único documento, e a busca às vezes traz um trecho próximo, mas não o melhor para a pergunta.
- As orientações vêm do conhecimento geral do modelo e não substituem um profissional de saúde.

## Próximos passos

- [x] **RAG:** responder com base em uma fonte confiável, começando pelo guia do Ministério da Saúde
- [ ] **Melhorar a busca** e acrescentar fontes sobre execução de exercícios e montagem de treino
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
├── base_conhecimento.py  chunks, embeddings e busca no guia
├── base/
│   └── guia_atividade_fisica.md  texto do guia, já convertido e revisado
└── requirements.txt   dependências
```

O banco `fithelper.db` é criado na primeira execução, e os vetores do guia (`base/vetores.json`) são gerados na primeira consulta. Ele e o `.env` ficam só no seu computador, fora do Git. As mensagens, o perfil e os treinos consultados são enviados à OpenAI para gerar as respostas.

## Fonte e licença do guia

O arquivo `base/guia_atividade_fisica.md` é uma conversão do *Guia de Atividade Física para a População Brasileira* (Ministério da Saúde, 2021), distribuído sob a licença [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). O texto foi convertido para Markdown, sem capa, créditos, sumário e imagens, e mantém a mesma licença.

## Autor

Projeto pessoal de **Filipe Chicre**, parte dos meus estudos em engenharia de agentes de IA.
