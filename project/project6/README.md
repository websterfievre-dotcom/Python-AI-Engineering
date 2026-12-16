# Project 6 · Chatbot que responde com base em um documento

O chatbot consulta um [manual fictício de RH](data/faq_document.txt) para responder perguntas sobre férias, contracheques, acesso e outros procedimentos. Primeiro ele divide e indexa o manual. Depois, a cada pergunta, busca os trechos mais relevantes e usa o conteúdo encontrado para elaborar a resposta. Se o documento não der base suficiente, ele diz que não encontrou a informação. Esse fluxo é chamado **RAG**.

## Teste rápido

Abra o terminal do VS Code **dentro de `project6`**. Rode uma linha por vez:

```powershell
py -m pip install -r requirements.txt
py -m src.build_index --demo
py main.py --demo --human "¿Puedo descargar mis recibos de nómina en PDF?"
```

O segundo comando deve mostrar **24 trechos e 24 embeddings**. O terceiro mostra a resposta e os títulos dos trechos, sem gastar créditos da OpenAI. Use Python 3.10 ou superior. Se `py` não funcionar, tente `python`. O primeiro uso do tokenizador pode baixar seu vocabulário.

## Use sua chave da OpenAI

1. Dentro de `project6`, copie **`.env.example`** para **`.env`**, ao lado da pasta `src`.
2. No **`.env`**, cole a chave depois de `OPENAI_API_KEY=` e salve. Pode usar a mesma chave do Project 5. O arquivo não deve ir para o GitHub.
3. Indexe o documento e faça uma consulta real:

```powershell
py -m src.build_index
py main.py --human "¿Puedo descargar mis recibos de nómina en PDF?"
```

Depois de indexar, você só precisa rodar a segunda linha para novas perguntas. Para usar outro arquivo `.txt`, indexe com `py -m src.build_index --document caminho/do/arquivo.txt`. Reindexe quando o documento mudar. O modo real usa créditos da API.

### Quer o JSON completo ou testar se ele sabe dizer «não sei»?

- Tire `--human` para ver o JSON completo, incluindo o texto dos trechos recuperados.
- Pergunte **`¿Cuánto paga la empresa por un seguro dental?`**. Esse dado não está no manual de exemplo, então o chatbot deve dizer que não encontrou informação suficiente.

```powershell
py -m unittest discover -s tests -v
```

[Arquitetura, avaliação e busca vetorial](TECHNICAL.md) · [Três respostas de exemplo em JSON](outputs/sample_queries.json)
