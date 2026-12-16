hora = "21:10"
hora_minutos = hora.split(":")
horas = int(hora_minutos[0])
print("Horas:", horas)
minutos = int(hora_minutos[1])
print("Minutos:", minutos)
total_minutos = (horas * 60) + minutos
print("Total de minutos:", total_minutos)