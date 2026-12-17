from pathlib import Path
import sqlite3

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
TOTAL_MUNICIPIOS = 92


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
    df["nome_municipio"] = df["nome_municipio"].str.replace(
        " (RJ)", "", regex=False
    )

    return df


def validar_bloco(df, nome):
    if len(df) != TOTAL_MUNICIPIOS:
        raise ValueError(
            f"{nome}: esperado {TOTAL_MUNICIPIOS} municípios, "
            f"encontrado {len(df)}"
        )

    if df["codigo_ibge"].nunique() != TOTAL_MUNICIPIOS:
        raise ValueError(f"{nome}: há códigos IBGE duplicados")


def validar_mesmos_municipios(df, codigos_esperados, nome):
    if set(df["codigo_ibge"]) != codigos_esperados:
        raise ValueError(f"{nome}: os municípios não batem com a base principal")

    if df.isna().any().any():
        raise ValueError(f"{nome}: há valores nulos após a conversão")


def main():
    df_esportes = ler_csv_sidra(BASE_DIR / "data/raw/esportes.csv")
    df_pib = ler_csv_sidra(BASE_DIR / "data/raw/PIBrj.csv")
    df_pop = ler_csv_sidra(BASE_DIR / "data/raw/populacao.csv")

    if len(df_pib) < 2 * TOTAL_MUNICIPIOS:
        raise ValueError("PIBrj.csv: faltam os blocos de PIB e VAB de serviços")

    if len(df_pop) < 2 * TOTAL_MUNICIPIOS:
        raise ValueError("populacao.csv: faltam os blocos de população e área")

    # Municípios
    validar_bloco(df_esportes, "esportes.csv")
    df_municipios = df_esportes[["codigo_ibge", "nome_municipio"]].copy()
    codigos_esperados = set(df_municipios["codigo_ibge"])

    # Oferta de esporte, recreação e lazer
    df_oferta_esporte = df_esportes[["codigo_ibge"]].copy()
    df_oferta_esporte["ano"] = 2021
    df_oferta_esporte["unidades_locais"] = (
        df_esportes["valor"].replace("-", "0").astype(int)
    )

    # Economia: os dois primeiros blocos do CSV são PIB e VAB de serviços
    fatia_pib = df_pib.iloc[0:92].copy()
    fatia_vab = df_pib.iloc[92:184].copy()
    validar_bloco(fatia_pib, "bloco de PIB")
    validar_bloco(fatia_vab, "bloco de VAB de serviços")

    fatia_pib["pib_mil"] = (
        fatia_pib["valor"].str.replace(",", ".", regex=False).astype(float)
    )
    fatia_vab["vab_servicos_mil"] = (
        fatia_vab["valor"].str.replace(",", ".", regex=False).astype(float)
    )

    df_economia = pd.merge(
        fatia_pib[["codigo_ibge", "pib_mil"]],
        fatia_vab[["codigo_ibge", "vab_servicos_mil"]],
        on="codigo_ibge",
        validate="one_to_one",
    )
    df_economia["ano"] = 2021

    # Demografia: os dois primeiros blocos são população e área.
    # O terceiro bloco, de densidade, é ignorado porque ela é calculada na view.
    fatia_pop = df_pop.iloc[0:92].copy()
    fatia_area = df_pop.iloc[92:184].copy()
    validar_bloco(fatia_pop, "bloco de população")
    validar_bloco(fatia_area, "bloco de área")

    fatia_pop["populacao"] = fatia_pop["valor"].astype(int)
    fatia_area["area_km2"] = (
        fatia_area["valor"].str.replace(",", ".", regex=False).astype(float)
    )

    df_demografia = pd.merge(
        fatia_pop[["codigo_ibge", "populacao"]],
        fatia_area[["codigo_ibge", "area_km2"]],
        on="codigo_ibge",
        validate="one_to_one",
    )
    df_demografia["ano"] = 2022

    validar_mesmos_municipios(df_oferta_esporte, codigos_esperados, "oferta")
    validar_mesmos_municipios(df_economia, codigos_esperados, "economia")
    validar_mesmos_municipios(df_demografia, codigos_esperados, "demografia")

    pasta_processados = BASE_DIR / "data/processed"
    pasta_processados.mkdir(parents=True, exist_ok=True)
    caminho_db = pasta_processados / "geomarketing.db"
    caminho_temp = pasta_processados / "geomarketing.db.tmp"

    if caminho_temp.exists():
        caminho_temp.unlink()

    try:
        with sqlite3.connect(caminho_temp) as conn:
            conn.execute("PRAGMA foreign_keys = ON;")

            schema = (BASE_DIR / "sql/01_schema.sql").read_text(encoding="utf-8")
            conn.executescript(schema)

            df_municipios.to_sql(
                "municipios", conn, if_exists="append", index=False
            )
            df_demografia.to_sql(
                "demografia", conn, if_exists="append", index=False
            )
            df_economia.to_sql(
                "economia", conn, if_exists="append", index=False
            )
            df_oferta_esporte.to_sql(
                "oferta_esporte", conn, if_exists="append", index=False
            )

        caminho_temp.replace(caminho_db)
    except Exception:
        if caminho_temp.exists():
            caminho_temp.unlink()
        raise

    print(f"Banco gerado em {caminho_db.relative_to(BASE_DIR)}")
    print(f"Municípios carregados: {len(df_municipios)}")


if __name__ == "__main__":
    main()
