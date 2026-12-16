# Validar uma data no formato dd/mm/aaaa, entrada pelo usuário.
# Por exemplo, 32/01/2025 é inválido
# Por exemplo, 29/02/2025 é inválido
# Por exemplo, 28/02/2024 é válido

data = input("Entre com uma data (dd/mm/aaaa): ")
data_dma = data.split("/")
dia = int(data_dma[0])
mes = int(data_dma[1])
ano = int(data_dma[2])
data_valida = True
match mes:
    case 4 | 6 | 9 | 11:
        if (dia < 1) or (dia > 30):
            data_valida = False
    case 1 | 3 | 5 | 7 | 8 | 10 | 12:
        if (dia < 1) or (dia > 31):
            data_valida = False
    case 2:
        if (ano % 4) == 0:
            if (dia < 1) or (dia > 29):
                data_valida = False
        else:
            if (dia < 1) or (dia > 28):
                data_valida = False
    case _: 
        print("Erro: mês inválido")
        data_valida = False
if (data_valida):
    print("Data válida")
else:
    print("Data inválida")