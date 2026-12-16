# Decisões técnicas · Project 7

## Orquestração

O fluxo usa componentes do **LangChain**, não um seletor externo. `RunnablePassthrough.assign` mantém a pergunta e acrescenta a classificação estruturada. `RunnableBranch` aciona **uma única instância** do agente RAG de RH, TI ou Finanças; os outros agentes não executam busca. Em caso ambíguo ou fora do escopo, a rota de fallback não consulta nenhuma coleção. O limiar de confiança de 0,65 é inicial e não foi calibrado. Não há ciclos de agentes, ferramentas que alterem dados ou handoff real para pessoas.

O [orquestrador](src/agents/orchestrator.py) usa exemplos que distinguem intenção de palavras-chave. O [agente RAG](src/agents/rag_agent.py) recupera até três trechos por cosseno na sua própria coleção. Três instâncias do mesmo agente mantêm lógica e contratos consistentes, mas cada instância tem sua loja, seu nome de trace e seu domínio de evidência. A geração só roda se houver evidência acima do limiar. Depois, o código recusa citações que não façam parte do contexto recuperado. Validar IDs não comprova, sozinho, que toda afirmação é fiel ao trecho.

## Dados e índices

As pastas `data/hr_docs`, `data/tech_docs` e `data/finance_docs` contêm manuais fictícios. Cada cabeçalho de segundo nível corresponde a uma política ou procedimento independente e vira um trecho com ID e arquivo de origem. Há 150 trechos distintos no total. `InMemoryVectorStore` (LangChain Core) e NumPy calculam a busca exata por cosseno. Faz sentido para 50 trechos por domínio; um ambiente com grande volume e atualizações concorrentes precisaria de armazenamento vetorial persistente e controles de acesso. O cache JSON muda quando o manual ou o modelo de embeddings muda, e não é versionado.

## Observabilidade

O [callback oficial do Langfuse para LangChain](https://langfuse.com/integrations/frameworks/langchain) é passado na configuração do fluxo raiz. Ele acompanha a classificação, a decisão condicional, a consulta ao agente, a recuperação, a geração e a validação de fontes. O cliente valida as credenciais e o CLI chama `flush()` antes de sair. Para depurar, verifique o valor de `department`, os IDs recuperados, os scores de similaridade e, por fim, se a resposta foi fundamentada. A autenticação e a entrega em uma conta Langfuse real devem ser confirmadas por quem executa com suas chaves. O teste local inspeciona a árvore de callbacks, sem exportar dados.

## Como avaliar

A suíte valida roteamento rotulado, isolamento de coleções, pergunta ambígua, baixa confiança, rejeição de citações inválidas e nomes dos spans. O notebook executa as consultas rotuladas em modo demo. A demo usa regras lexicais e embeddings de hashing, não um modelo semântico. Os acertos locais não são uma estimativa de qualidade em produção. Compare as mesmas consultas em modo real, examine os erros no Langfuse e só depois ajuste os limiares. Jurídico e o avaliador bônus ficam fora deste escopo.
