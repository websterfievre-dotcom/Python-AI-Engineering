# Project 5 · Assistente de suporte

Recebe uma pergunta, sugere uma resposta e próximos passos, e registra **tokens, tempo e custo estimado**. Não consulta um manual nem acessa a conta do cliente. O resultado padrão é JSON, com acentos e indentação.

## Teste rápido

Abra o terminal do VS Code **dentro de `project5`** e rode:

```powershell
py src/run_query.py --demo --human "No puedo entrar a mi cuenta"
```

Esse teste não precisa de chave, não instala dependências e não gasta créditos. A resposta da demo é fixa. Use Python 3.10 ou superior. Se `py` não funcionar, tente `python`.

## Use sua chave da OpenAI

1. Na pasta `project5`, copie **`.env.example`** e chame a cópia de **`.env`**. Eles ficam lado a lado.
2. No **`.env`**, cole sua chave depois de `OPENAI_API_KEY=` e salve. O Git ignora o arquivo. Não publique sua chave.
3. No mesmo terminal, rode:

```powershell
py src/run_query.py --human "Como recupero minha conta?"
```

Se aparecer **`Origem: openai | Status: ok`**, a chamada real funcionou. As métricas ficam em **`metrics/local_metrics.csv`**. Tire `--human` se quiser o JSON completo.

## Testes e detalhes

```powershell
py -m unittest discover -s tests -v
```

[Detalhes técnicos e solução de problemas](TECHNICAL.md) · [Relatório em inglês](reports/PI_report_en.md) · [Métricas de demonstração](metrics/metrics.csv)
