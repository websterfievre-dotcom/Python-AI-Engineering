def entrar_data():
    data = input("Entre com uma data (dd/mm/aaaa): ")
    data_dma = data.split("/")
    dia = int(data_dma[0])
    mes = int(data_dma[1])
    ano = int(data_dma[2])
    return dia, mes, ano

def validar_data(dia, mes, ano):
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
    return data_valida

def verificar_data(data):
    if (data_valida):
        print("Data válida")
    else:
        print("Data inválida")

dia, mes, ano = entrar_data()
data_valida = validar_data(dia, mes, ano)
verificar_data(data_valida)
