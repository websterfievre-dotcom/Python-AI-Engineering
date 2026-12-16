# Assessment — Sistema de Caixa de Supermercado

Projeto de programação procedural em Python. A pasta mantém o nome solicitado: Assesment.

## Execução
Na raiz do repositório, execute `python Assesment/main.py`.

## Organização
- main.py: abertura, menu e fechamento do caixa.
- produtos.py: leitura, gravação e consulta de produtos.
- atendimento.py: atendimento, validações e baixa de estoque.
- relatorios.py: nota fiscal simulada e resumo de vendas.
- produtos.csv: estoque persistente, sem cabeçalho.

## Requisitos do enunciado
1. Diretório próprio para programas e arquivos.
2. Ler CSV com ID, nome, quantidade e preço; usar listas, sem dicionários ou classes próprias.
3. Gravar estoque atualizado no fechamento.
4. Iniciar e finalizar atendimento de vários clientes.
5. Identificar clientes sequencialmente.
6. Armazenar itens em listas com ID, nome, quantidade, preço unitário e total.
7. Calcular quantidade vezes preço.
8. Validar ID e informar produto não cadastrado.
9. Validar quantidade positiva, sem impedir venda acima do estoque.
10. Dar baixa no estoque.
11. Exibir nota fiscal simulada com cliente, data, tabela, itens e total.
12. Exibir clientes atendidos, totais individuais e total de vendas.
13. Listar produtos com estoque igual a zero.
14. Gravar CSV atualizado.
15. Problema com caixas simultâneos: dois caixas podem ler o mesmo estoque e sobrescrever as alterações um do outro, causando perda de atualizações.
16. Solução possível: coordenar acesso exclusivo ao arquivo durante todo o ciclo de leitura, alteração e gravação, relendo o estoque atualizado dentro desse ciclo. Uma alternativa mais robusta é um banco de dados com transações. O projeto implementa apenas um caixa.

## Observações
Funções pequenas, passagem de parâmetros, sem variáveis globais de dados. Formatação nativa de Python, sem Tabulate. Conforme o enunciado, estoque negativo é permitido e o relatório de falta lista somente estoque igual a zero. O CSV é alterado ao fechar o caixa; para repetir o cenário inicial, restaure os cinco registros originais.
