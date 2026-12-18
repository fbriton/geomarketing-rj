import json
import sqlite3

import pandas as pd
import plotly.express as px

# --- Carregar os dados da view ---
conn = sqlite3.connect("data/processed/geomarketing.db")
df = pd.read_sql_query("SELECT * FROM vw_panoramarj", conn)
conn.close()

# Medianas usadas como referência da análise (e dos quadrantes, a seguir)
vab_per = df["vab_per_capita"].median()
unidades_10k = df["unidades_por_10k_hab"].median()

# --- Carregar a malha municipal do IBGE ---
with open("data/raw/malha_rj_municipios.geojson", encoding="utf-8") as f:
    geojson = json.load(f)

# --- Validar a ligação entre tabela e malha ---
# No banco o código é número; na malha, texto. Converter antes de cruzar.
df["codigo_ibge"] = df["codigo_ibge"].astype(str)

codigos_banco = set(df["codigo_ibge"])
codigos_mapa = {feature["properties"]["codarea"] for feature in geojson["features"]}

# Sem essas travas, um código desencontrado viraria município sem pintura,
# em silêncio, no mapa.
assert codigos_banco == codigos_mapa, "Os códigos não são os mesmos nos dois lados"
assert len(codigos_banco) == 92 and len(codigos_mapa) == 92, "O número de municípios não é 92 nos dois lados"
assert len(df) == 92, "O número de municípios não é 92"

# As métricas que entram nos gráficos não podem ter buracos.
assert df["unidades_por_10k_hab"].isna().sum() == 0, "Há nulos em unidades_por_10k_hab"
assert df["vab_per_capita"].isna().sum() == 0, "Há nulos em vab_per_capita"

# --- Mapa coroplético da oferta ---
fig = px.choropleth_map(
    df,
    title="Oferta formal de esporte, recreação e lazer por município — RJ",
    geojson=geojson,
    locations="codigo_ibge",
    featureidkey="properties.codarea",
    color="unidades_por_10k_hab",
    hover_name="nome_municipio",
    hover_data={
        "codigo_ibge": False,
        "unidades_locais": True,
        "populacao": True,
        "vab_per_capita": True,
        "densidade_populacional": True,
        "pib_per_capita": True,
    },
    map_style="carto-positron",
    zoom=6,
    center={"lat": -22.2, "lon": -42.7},
    labels={
        "unidades_por_10k_hab": "Unidades por 10 mil hab.",
        "unidades_locais": "Unidades locais",
        "populacao": "População (2022)",
        "vab_per_capita": "VAB de serviços per capita (R$)",
        "densidade_populacional": "Densidade (hab/km²)",
        "pib_per_capita": "PIB per capita total — contraste (R$)",
    },
)

fig.write_html("outputs/mapa_oferta_rj.html", include_plotlyjs="cdn")