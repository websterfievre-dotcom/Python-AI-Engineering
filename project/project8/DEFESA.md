# Roteiro de defesa | 30 minutos

1. **3 min | Problema.** A LegalMove precisa comparar originais e adendas de maneira repetível antes da revisão humana.
2. **6 min | Caso simples.** Abra as duas imagens, rode a análise e compare a cláusula 2. A adenda só substitui essa cláusula; as demais não foram removidas.
3. **7 min | Caso complexo.** Mostre a ampliação territorial, a remoção explícita da restrição e a inclusão do aviso em 48 horas. Confira as cláusulas 2, 3 e 5 e mostre que as cláusulas 1 e 4 não mudaram.
4. **6 min | Langfuse.** Com `LANGFUSE_CAPTURE_CONTENT=true` somente nos documentos fictícios, abra `contract-analysis`, compare as duas transcrições, abra o mapa do primeiro agente e o relatório do segundo. Mostre tokens e duração das gerações; a validação Pydantic não usa tokens.
5. **8 min | Decisões e perguntas.** Mostre o código e explique os limites.

## Respostas curtas para praticar

- **Por que dois agentes?** Um identifica qual cláusula corresponde a qual. O outro só decide o que mudou, comparando os dois textos. Essa divisão dá dois pontos independentes para inspecionar, mas custa mais latência e tokens.
- **Por que GPT-4o na leitura?** O enunciado pede visão multimodal. O modelo lê a imagem e retorna texto estruturado com numeração e indicação de áreas ilegíveis, sem precisar de OCR separado.
- **Como confio no JSON?** A OpenAI recebe o esquema e o Pydantic valida o resultado. Os três campos são obrigatórios e chaves extras são rejeitadas. O esquema não verifica se o modelo entendeu corretamente o contrato: os casos de referência e a revisão humana servem para isso.
- **Se uma cláusula não está na adenda, ela sumiu?** Não quando a adenda é parcial. No caso complexo a remoção está escrita de forma explícita.
- **Como simulo uma falha?** Mostre um caminho inexistente e explique que há validação de arquivo antes de chamar a API. Os testes também simulam uma transcrição ilegível e verificam que o fluxo para.
- **Se a rede falhar na apresentação?** Rode as mesmas imagens em `--demo` e explique que ela usa transcrições locais, sem provar que a visão funcionou. Antes da apresentação, teste as duas execuções reais e abra as traces para poder mostrá-las.
