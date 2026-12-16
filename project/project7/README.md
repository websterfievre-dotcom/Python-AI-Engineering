# Project 7 · Suporte multiagente com LangChain e Langfuse

Um orquestrador classifica cada pergunta como **RH, TI ou Finanças**. O agente escolhido busca apenas no manual daquela área e responde citando os trechos. Quando a intenção está ambígua, o sistema pede esclarecimento em vez de escolher uma área por força. Os três manuais da Nimbus Suite são fictícios e têm **50 trechos por área**.

## 1. Teste sem chaves

Abra o terminal dentro de `project7`. Use Python 3.11 ou 3.12 (testado com 3.12).

```powershell
py -m pip install -r requirements.txt
py -m src.multi_agent_system --demo "A tela do contracheque não abre."
py -m src.multi_agent_system --demo "Como baixar o contracheque?"
```

A primeira pergunta deve ir para **TI**; a segunda, para **Finanças**. O termo é o mesmo, mas a intenção muda. Com `--demo`, a busca e as regras de roteamento rodam localmente: não há chamada paga nem envio de rastros. Ela não mede a precisão do modelo real.

## 2. Rode com OpenAI e Langfuse

1. Copie o **`.env.example`** para **`.env`** dentro de **project7**. Nunca coloque as chaves no exemplo ou no GitHub.
2. Em `OPENAI_API_KEY`, use a chave da OpenAI que você já tem. No seu projeto do Langfuse, copie também `LANGFUSE_PUBLIC_KEY` e `LANGFUSE_SECRET_KEY`. Ajuste `LANGFUSE_HOST` se o projeto usar outra região. As chaves de um serviço não substituem as do outro.
3. Execute e depois abra a seção **Tracing** do seu projeto Langfuse:

```powershell
py -m src.multi_agent_system "A tela do contracheque não abre."
```

Procure a execução `project7_support_workflow` e abra as etapas **classify_intent → route_by_department → rag_agent_tech → retrieve_tech → generate_tech → validate_sources**. A primeira execução real cria os três índices com a API de embeddings e os salva no cache local. A consulta real chama o modelo para escolher a área e, quando há evidência, para gerar a resposta. Para testar **só o Langfuse**, use `--trace-demo`: o fluxo fica simulado, mas o rastro vai ao Langfuse.

Use perguntas fictícias: os rastros podem conter a pergunta, os trechos recuperados e a resposta. O projeto não envia tickets a equipes reais nem executa alterações nas contas.

## 3. Notebook e testes

```powershell
py -m jupyter notebook multi_agent_system.ipynb
py -m unittest discover -s tests -v
```

No notebook, rode as seis seções **de cima para baixo**. Por padrão, `USE_LIVE = False` executa a demo. Só altere para `True` após preencher o `.env`. O arquivo [test_queries.json](test_queries.json) tem casos rotulados, incluindo perguntas ambíguas, jurídicas e termos iguais com intenções diferentes. [Detalhes técnicos](TECHNICAL.md) · [Resultados da demo](outputs/sample_runs.json)
