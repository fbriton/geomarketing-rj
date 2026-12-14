import pandas as pd
import os
import sqlite3

def ler_csv_sidra(caminho):
    df = pd.read_csv(
        caminho,
        sep=";",
        encoding="utf-8-sig",
        names=["codigo_ibge", "nome_municipio", "valor"],
        dtype=str,
    )

    filtro = (
        df["codigo_ibge"].str.startswith("33", na=False)
        & (df["codigo_ibge"].str.len() == 7)
    )
    df = df[filtro].copy().reset_index(drop=True)

    df["codigo_ibge"] = df["codigo_ibge"].astype(int)
    df["nome_municipio"] = df["nome_municipio"].str.replace(" (RJ)", "", regex=False)

    return df

df_esportes = ler_csv_sidra("data/raw/esportes.csv")
df_pib = ler_csv_sidra("data/raw/PIBrj.csv")
df_pop = ler_csv_sidra("data/raw/populacao.csv")

# municipios
df_municipios = df_esportes[["codigo_ibge", "nome_municipio"]].copy()

#ofertas
df_oferta_esporte = df_esportes[["codigo_ibge"]].copy()

df_oferta_esporte["ano"] = 2021

df_oferta_esporte["unidades_locais"] = df_esportes["valor"].replace("-", "0").astype(int)

#economia
fatia_pib = df_pib.iloc[0:92].copy()

fatia_vab = df_pib.iloc[92:184].copy()

fatia_pib["pib_mil"] = fatia_pib["valor"].str.replace(",", ".", regex=False).astype(float)

fatia_vab["vab_servicos_mil"] = fatia_vab["valor"].str.replace(",", ".", regex=False).astype(float)

df_economia = pd.merge(
    fatia_pib[["codigo_ibge", "pib_mil"]],
    fatia_vab[["codigo_ibge", "vab_servicos_mil"]],
    on="codigo_ibge"
)
df_economia["ano"] = 2021

#populacao
fatia_pop = df_pop.iloc[0:92].copy()

fatia_area = df_pop.iloc[92:184].copy()

fatia_pop["populacao"] = fatia_pop["valor"].astype(int)

fatia_area["area_km2"] = fatia_area["valor"].str.replace(",", ".", regex=False).astype(float)

df_demografia = pd.merge(
    fatia_pop[["codigo_ibge","populacao" ]],
    fatia_area[["codigo_ibge","area_km2" ]],
    on="codigo_ibge"
)
df_demografia["ano"] = 2022

os.makedirs("data/processed", exist_ok=True)
caminho_db = "data/processed/geomarketing.db"

if os.path.exists(caminho_db):
    os.remove(caminho_db)

conn = sqlite3.connect(caminho_db)
conn.execute("PRAGMA foreign_keys = ON;")

with open("sql/01_schema.sql", "r", encoding="utf-8") as f:
    conn.executescript(f.read())

df_municipios.to_sql("municipios", conn, if_exists="append", index=False)
df_demografia.to_sql("demografia", conn, if_exists="append", index=False)
df_economia.to_sql("economia", conn, if_exists="append", index=False)
df_oferta_esporte.to_sql("oferta_esporte", conn, if_exists="append", index=False)

conn.commit()
conn.close()