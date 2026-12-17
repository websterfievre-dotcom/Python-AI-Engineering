# Project 8 | LegalMove: comparação de contratos

Compare a imagem de um contrato com a imagem da adenda. O programa responde em JSON quais cláusulas mudaram, quais assuntos foram afetados e o que mudou. Os exemplos são fictícios.

## 1. Testar sem chaves

Abra o PowerShell na pasta `project/project8`. Python 3.12 recomendado.

```powershell
py -m pip install -r requirements.txt
py -m src.main --demo data/test_contracts/simple_original.png data/test_contracts/simple_amendment.png
py -m src.main --demo data/test_contracts/complex_original.png data/test_contracts/complex_amendment.png
```

O caso simples deve mostrar a cláusula **2**: USD 800 → 950 e dia 10 → 15. O complexo deve mostrar **2, 3 e 5**: mudança territorial, remoção de uma restrição e adição de uma cláusula de incidentes. O resultado fica no terminal. A demo valida as imagens e simula a transcrição com arquivos de referência; ela **não testa a visão da OpenAI** nem envia dados pela rede.

## 2. Testar de verdade com OpenAI e Langfuse

O projeto cria o arquivo local `.env` na primeira execução, inclusive na demo. Se ele já existir, não muda nada. Para criar e abrir o arquivo sem rodar a comparação, execute dentro de `project8`:

```powershell
py -m src.setup_env
notepad .env
```

Preencha **`OPENAI_API_KEY`** com sua chave OpenAI e **`LANGFUSE_PUBLIC_KEY`** e **`LANGFUSE_SECRET_KEY`** com as duas chaves de um projeto no Langfuse. Se quiser separar as execuções dos Projects 7 e 8 no dashboard, crie um projeto Langfuse separado. Deixe **`LANGFUSE_HOST`** como está se seu projeto abre em `cloud.langfuse.com`; use o endereço da sua região se for diferente. O programa lê o `.env` automaticamente. Nunca publique esse arquivo.

Para a defesa com os exemplos fictícios, mude **`LANGFUSE_CAPTURE_CONTENT=true`** para ver transcrições, mapa e resumo nos spans. Deixe **`false`** em outros casos. Rode os dois exemplos sem `--demo`:

```powershell
py -m src.main data/test_contracts/simple_original.png data/test_contracts/simple_amendment.png
py -m src.main data/test_contracts/complex_original.png data/test_contracts/complex_amendment.png
```

Abra **Tracing** no projeto do Langfuse e expanda a execução `contract-analysis`. As quatro chamadas à OpenAI apontam modelo e uso de tokens quando a API entrega esses dados. Cada etapa tem duração. Para testar **só o Langfuse** sem consumir a OpenAI, use `--trace-demo` no lugar de `--demo`; esse modo não gera tokens de modelo.

## Como funciona

```mermaid
flowchart TD
    A["Imagem do original + imagem da adenda"] --> B["Pillow: verifica formato, tamanho e integridade"]
    B --> C["GPT-4o Vision: duas transcrições usando base64"]
    C --> D["ContextualizationAgent: mapa de cláusulas e escopo da adenda"]
    D --> E["ExtractionAgent: textos + mapa → diferenças"]
    E --> F["Pydantic: valida os três campos"]
    F --> G["JSON no terminal"]
```

O LangChain encadeia as etapas. O primeiro agente compara a **estrutura**, sem decidir o que mudou; o segundo usa esse mapa como índice e verifica as mudanças diretamente nos dois textos. Assim dá para investigar se uma falha veio da transcrição, do mapa ou da extração. O custo dessa separação é uma chamada de modelo a mais do que uma solução de agente único. GPT-4o foi escolhido para visão porque o enunciado exige um modelo capaz de ler texto e estrutura de uma imagem; o código usa imagens de alta resolução lógica (`detail=high`) e preserva a numeração das cláusulas no prompt. **Atenção para a defesa:** mantive `gpt-4o` como padrão para cumprir o enunciado, mas a OpenAI lista **14/01/2027** como data de desligamento na API. Se a defesa for depois, confirme com seu professor se pode usar o sucessor oficial e configure `OPENAI_VISION_MODEL=gpt-6-luna` e `OPENAI_TEXT_MODEL=gpt-6-luna` no `.env`, depois rode os dois casos reais novamente. [Cronograma da OpenAI](https://developers.openai.com/api/docs/deprecations)

```text
contract-analysis
  ├─ parse_original_contract
  ├─ parse_amendment_contract
  ├─ contextualization_agent
  ├─ extraction_agent
  └─ validate_output
```

O JSON tem exatamente `sections_changed` (lista de identificadores), `topics_touched` (lista de temas) e `summary_of_the_change` (texto em espanhol). Uma adenda **parcial** não exclui uma cláusula só porque não a menciona. Uma remoção deve ser explícita ou corresponder a uma versão que declare substituir todo o contrato. Veja as [saídas de referência](data/test_contracts/README.md).

## Testes e limites

```powershell
py -m unittest discover -s tests -v
```

Inclui CLI com casos de referência, esquema estrito, arquivo inválido, texto ilegível, documentos incompatíveis, hierarquia de trace e requisições do SDK da OpenAI com rede simulada. Aceita um PNG ou JPEG estático por documento, até 12 MiB e 20 megapixels. Não aceita PDF direto ou contratos com várias páginas. Se a visão detectar áreas ilegíveis ou o agente detectar documentos incompatíveis, a análise para sem emitir um relatório parcial. O esquema valida a estrutura, não a precisão jurídica; evidências e valores devem ser revisados por uma pessoa. Não há decisão, encaminhamento automático ou parecer jurídico.

As imagens são enviadas à OpenAI no modo real. As imagens em base64 e as chaves não são enviadas ao Langfuse pelo código. O conteúdo textual não é enviado à trace por padrão; a opção de captura é para material fictício durante a defesa. Metadados, incluindo nomes dos arquivos, continuam aparecendo. Não use contratos reais sem autorização da organização.

Para apresentar: veja o [roteiro de defesa](DEFESA.md). Referências: [OpenAI Vision](https://developers.openai.com/api/docs/guides/images-vision) e [tracing do Langfuse](https://langfuse.com/docs/observability/get-started).
