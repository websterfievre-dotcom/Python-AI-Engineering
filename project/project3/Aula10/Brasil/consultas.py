def consultar_maior_menor_estado(df):
    print("\nMaior estado:")
    df_temp = df[df["Área (km²)"] == df["Área (km²)"].max()]
    print(df_temp[["UF", "Área (km²)"]].to_string(index=False))
    print(print("\nMenor estado:"))
    df_temp = df[df["Área (km²)"] == df["Área (km²)"].min()]
    print(df_temp[["UF", "Área (km²)"]].to_string(index=False))

def consultar_top5_PIB(df):
    print("\nTop5 do PIB")
    print(df[["UF", "PIB"]].sort_values(by=["PIB"], ascending=False).head(5).to_string(index=False))