# Contratos de teste fictícios

| Caso | Original | Adenda | O que deve aparecer |
|---|---|---|---|
| Simples | `simple_original.png` | `simple_amendment.png` | Cláusula 2: USD 800 → 950; vencimento dia 10 → 15. As cláusulas 1 e 3 ficam intactas. |
| Complexo | `complex_original.png` | `complex_amendment.png` | Cláusula 2: Argentina → Argentina e Uruguai; cláusula 3 removida; cláusula 5 adicionada (notificação em 48 horas). |

`transcriptions.json` guarda o texto de referência dos quatro PNGs, indexado pelo hash do arquivo para a demo local. Os arquivos `expected_*.json` são saídas da demo (não são resultados de uma chamada real à OpenAI). `tools/generate_fixtures.py` gera novamente as imagens e as transcrições. As imagens prontas são suficientes para executar o projeto.
