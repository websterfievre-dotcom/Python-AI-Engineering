# Roteiro de estudo · Reservas de Hotel

Use o mesmo cenário nas quatro etapas: o quarto 101 está reservado de 10 a 12 de junho. Alguém tenta reservar de 11 a 13. O sistema precisa recusar.

## 1. Modele o problema

- Abra `models.py` e leia `Stay`. Que erro aparece ao usar o mesmo dia como entrada e saída?
- Sem olhar o código, escreva a condição que detecta a sobreposição. Teste também a entrada no dia 12. Explique por que um limite usa `<`, e não `<=`.

## 2. Siga o fluxo da reserva

- Rode `py -m hotel demo`.
- Coloque um breakpoint em `HotelService.reserve()`. Acompanhe a primeira chamada bem-sucedida e a segunda que falha.
- Anote onde cada validação acontece. Por exemplo, formatar uma data digitada é responsabilidade da interface. Decidir se o quarto está disponível é responsabilidade do serviço.

## 3. Entenda o banco e os testes

- Veja por que consultas SQL usam `?` e recebem os dados separadamente.
- Leia `SQLiteRepository.session()`. O `BEGIN IMMEDIATE` protege a sequência “verificar e gravar”. Sem isso, duas requisições poderiam encontrar o quarto livre antes de qualquer gravação.
- Rode somente o teste de concorrência: `py -m unittest discover -s tests -k concurrent -v`.
- Explique por que cada teste cria seu próprio banco temporário e usa um relógio controlado.

## 4. Implemente uma melhoria sem copiar a solução

**Desafio:** permitir trocar de quarto sem perder a reserva original. Escreva estes testes antes de alterar o serviço:

1. O novo quarto tem a capacidade necessária e está livre: a troca funciona.
2. O novo quarto está ocupado: a reserva original continua igual.
3. A reserva já está em check-in: a troca é recusada.

Escolha se o preço muda ou não na troca, anote a regra e teste a escolha. Em uma entrevista, mostre o teste da troca recusada e explique como ele protege os dados existentes.
