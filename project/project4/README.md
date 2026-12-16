# Project 4 · Sistema de Reservas de Hotel

Projeto de estudo em **Python 3.10+**, com **programação orientada a objetos**, **SQLite** e testes automatizados. É uma aplicação de terminal para uma recepção de hotel. Não precisa instalar dependências.

## Comece aqui

Abra o PowerShell na raiz do repositório:

```powershell
cd project/project4
py -m hotel demo
py -m unittest discover -s tests -v
```

Se `py` não estiver disponível, use `python`. A demo cadastra um quarto e um hóspede fictício, cria uma reserva, mostra a recusa de uma reserva conflitante e faz check-in e check-out. Ela usa um banco temporário e não grava no seu banco local.

## Use seu próprio banco

```powershell
$entrada = (Get-Date).ToString('yyyy-MM-dd')
$saida = (Get-Date).AddDays(2).ToString('yyyy-MM-dd')

py -m hotel add-room 101 "Quarto duplo" 2 149.90
py -m hotel add-guest "Hóspede Exemplo" hospede@example.com
py -m hotel available $entrada $saida --people 2
py -m hotel reserve 1 101 $entrada $saida --people 2
py -m hotel show 1
py -m hotel reservations --status reserved
py -m hotel check-in 1
```

Os IDs acima pressupõem um banco novo. Os comandos de cadastro exibem os IDs ou números que você deve usar. Os dados ficam em `hotel.sqlite3`. Para usar outro arquivo, coloque `--db treino.sqlite3` **antes** do comando. Não publique o banco: ele pode conter dados de hóspedes.

| Comando | O que faz |
| --- | --- |
| `rooms` / `guests` | Lista os cadastros |
| `available ENTRADA SAIDA --people 2` | Filtra por período e capacidade |
| `reschedule ID ENTRADA SAIDA` | Remarca uma reserva ainda não iniciada |
| `cancel ID` | Cancela e libera o quarto; o histórico fica no banco |
| `check-out ID` | Registra a saída a partir da data prevista |
| `--help` | Mostra todos os comandos; use `reserve --help` para ver os argumentos |

## Regras que o código protege

- **Não há duas reservas ativas para o mesmo quarto em períodos sobrepostos.** Uma saída dia 12 e uma nova entrada dia 12 são compatíveis: o dia da saída não é uma noite reservada.
- **O check-in não pode ocorrer se o quarto ainda estiver ocupado**, mesmo que a reserva anterior já tenha passado do dia de saída.
- **A quantidade de hóspedes não pode passar da capacidade**, e uma reserva nova não pode começar no passado.
- **O preço é exato.** A diária é guardada em centavos e gravada na reserva. Duas noites a 149,90 custam 299,80. O projeto não cobra, estorna nem aplica impostos.
- **O estado importa.** Uma reserva confirmada pode ser cancelada ou receber check-in. Depois do check-in, só pode avançar para check-out. Por simplicidade, este projeto não permite saída antecipada.

## Como estudar

| Abra | Faça esta pergunta |
| --- | --- |
| [hotel/models.py](hotel/models.py) | O que `Stay` garante quando é criado? Como `Reservation.total` é calculado? |
| [hotel/service.py](hotel/service.py) | Em que ordem `reserve()` verifica hóspede, quarto, capacidade e datas? |
| [hotel/repository.py](hotel/repository.py) | Onde o SQLite recebe esses dados? Por que a verificação e a gravação ficam na mesma transação? |
| [hotel/cli.py](hotel/cli.py) | Como um comando digitado chega ao serviço? O que muda se o terminal virar uma API? |
| [tests/test_hotel.py](tests/test_hotel.py) | Qual teste demonstra que duas pessoas não conseguem reservar o mesmo quarto ao mesmo tempo? |

Siga uma reserva do início ao fim: **terminal → serviço → repositório → SQLite → confirmação**. A reserva **tem uma** estadia (`Stay`): isso é composição. Não há herança artificial entre hóspedes, quartos e reservas, pois eles cumprem papéis diferentes.

Para se preparar para entrevistas, faça uma alteração por conta própria, com um teste: permita trocar de quarto, mas mantenha a reserva original se o novo quarto não estiver disponível. Depois explique por que um teste de sobreposição é diferente de um teste de concorrência. Veja também o [roteiro de estudo](STUDY.md).

Este é um projeto de portfólio local, não um sistema para operação real. Não inclui login, pagamentos, impostos, horários de check-in, migrações de produção ou backups.
