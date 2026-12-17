# Project 9 | Triagem de documentos por imagem

Um protótipo em Python com tela de upload. A análise responde se a imagem **parece ser uma identidade e está legível**, não se o documento é autêntico ou pertence a alguém.

## Enunciado

Imagine que você trabalha no cadastro de clientes de uma empresa. A equipe recebe fotos borradas, cortadas e até recibos quando o formulário pede um documento de identidade. Crie uma etapa de triagem que ajude o usuário a corrigir o envio antes da revisão humana.

### O que implementar e demonstrar

1. Uma tela para escolher uma imagem PNG ou JPEG e visualizar a prévia.
2. Um endpoint FastAPI que valide o arquivo, classifique o tipo e avalie a legibilidade.
3. Um resultado claro: **Pronto para revisão**, **Envie outra foto** ou **Documento incorreto**. A classificação do modelo tem dois campos fixos; as regras em Python escolhem o próximo passo.
4. Três casos fictícios que possam ser testados sem internet: identidade legível, identidade borrada e recibo legível. Um modo separado usa OpenAI Vision para avaliar imagens fictícias fora desses exemplos.
5. Testes de resultados esperados, uploads inválidos, limites de tamanho e proteção do arquivo `.env`.

Fora do escopo: verificar autenticidade, comparar rostos, extrair dados pessoais, salvar fotos ou aprovar cadastros.

## Teste rápido no Windows, sem chave

Abra o PowerShell na pasta **`project/project9`**. Use Python 3.12 (versão testada).

```powershell
py -m pip install -r requirements.txt
py -m uvicorn src.main:app
```

Deixe o terminal aberto e acesse **[http://127.0.0.1:8000](http://127.0.0.1:8000)** no navegador. Clique em um dos exemplos e depois em **Analisar imagem**:

| Exemplo | O que deve aparecer |
| --- | --- |
| Identidade legível | **Pronto para revisão** |
| Foto borrada | **Envie outra foto** |
| Recibo | **Documento incorreto** |

Você também pode escolher os três arquivos na pasta `data/examples/` pelo botão de upload. A demo compara o arquivo exato com os exemplos conhecidos: ela não chama IA nem tenta adivinhar o conteúdo de outros arquivos. Para parar o servidor, pressione **Ctrl+C**.

## Testar com a OpenAI

A primeira execução cria o `.env` automaticamente. Um `.env` existente não é sobrescrito. Para criar o arquivo antes de iniciar, use `py -m src.config`.

1. Dentro de `project9`, abra `notepad .env`.
2. Mude `TRIAGE_MODE=demo` para `TRIAGE_MODE=openai` e preencha `OPENAI_API_KEY` com sua chave. Não precisa de Langfuse.
3. Salve, reinicie o servidor com `py -m uvicorn src.main:app` e atualize a página. A tela vai indicar **Modo OpenAI**.
4. Use somente imagens fictícias. Você pode testar os exemplos ou criar uma imagem de treinamento totalmente nova. O modo real consome créditos e pode classificar um caso ambíguo de forma diferente da demo.

O protótipo não grava os uploads em arquivos nem registra o conteúdo no log. Ele remove metadados como EXIF antes de enviar a imagem à OpenAI no modo real, mas **não remove o que estiver escrito ou visível na imagem**. Não envie documentos de verdade. Não exponha este servidor de estudo à internet sem controles de acesso, limites e revisão de privacidade. Nunca publique o `.env`.

## Entender o código

```text
Navegador → POST /api/triage → valida e normaliza a imagem
            → demo local OU OpenAI Vision → define a ação em Python → JSON → tela
```

- `src/main.py`: rotas FastAPI. O limite de 5 MiB também é aplicado enquanto os bytes chegam.
- `src/triage.py`: validação com Pillow, respostas estruturadas da OpenAI via Pydantic e regras da triagem.
- `src/static/`: HTML, CSS e JavaScript, sem precisar instalar Node para usar a tela.
- `data/examples/`: três imagens sintéticas, sem dados reais; geradas por `tools/generate_examples.py`.

A API recebe a imagem diretamente no corpo da requisição. A documentação fica em **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**. Exemplo no PowerShell, com o servidor aberto em outro terminal:

```powershell
curl.exe -H "Content-Type: image/png" --data-binary "@data/examples/recibo.png" http://127.0.0.1:8000/api/triage
```

O JSON inclui `document_type`, `quality`, `decision`, `message` e `mode`. Regras: imagem ruim ou indefinida pede nova foto; imagem legível de tipo errado é recusada; identidade legível segue para revisão. **Pronto para revisão** não é **identidade verificada**.

### Testes automatizados

```powershell
py -m unittest discover -s tests -v
```

Os testes não precisam de chave: cobrem as três decisões, a API, a remoção de metadados e a requisição do SDK OpenAI com resposta simulada.

Referências: [FastAPI](https://fastapi.tiangolo.com/) e [OpenAI: imagens e visão](https://developers.openai.com/api/docs/guides/images-vision).
