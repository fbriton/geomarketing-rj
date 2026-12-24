import json
import math
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px

BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = BASE_DIR / "outputs"

# Carregar os dados da view
conn = sqlite3.connect(BASE_DIR / "data" / "processed" / "geomarketing.db")
df = pd.read_sql_query("SELECT * FROM vw_panoramarj", conn)
conn.close()

# Carregar a malha municipal do IBGE
with open(BASE_DIR / "data" / "raw" / "malha_rj_municipios.geojson", encoding="utf-8") as f:
    geojson = json.load(f)

# Validar a ligação entre tabela e malha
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
# O eixo X do scatter é logarítmico: valor zero ou negativo sumiria do
# gráfico em silêncio, sem erro.
assert (df["vab_per_capita"] > 0).all(), "Há vab_per_capita menor ou igual a zero"
assert df["pib_per_capita"].isna().sum() == 0, "Há nulos em pib_per_capita"
assert df["densidade_populacional"].isna().sum() == 0, "Há nulos em densidade_populacional"
assert df["populacao"].isna().sum() == 0, "Há nulos em populacao"
assert df["unidades_locais"].isna().sum() == 0, "Há nulos em unidades_locais"

# Medianas entre os 92 municípios (cada um pesando igual), calculadas só
# depois das validações: são as linhas de corte dos quadrantes.
mediana_vab = df["vab_per_capita"].median()
mediana_oferta = df["unidades_por_10k_hab"].median()

# Mapa coroplético da oferta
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
        "unidades_por_10k_hab": ":.2f",
        "unidades_locais": True,
        "populacao": ":,",
        "vab_per_capita": ":,.0f",
        "densidade_populacional": ":.1f",
        "pib_per_capita": ":,.0f",
    },
    map_style="carto-positron",
    zoom=7.2,
    center={"lat": -22.05, "lon": -42.9},
    labels={
        "unidades_por_10k_hab": "Unidades por 10 mil hab.",
        "unidades_locais": "Unidades locais",
        "populacao": "População (2022)",
        "vab_per_capita": "VAB de serviços per capita (R$)",
        "densidade_populacional": "Densidade (hab/km²)",
        "pib_per_capita": "PIB per capita total — contraste (R$)",
    },
)

# A pasta de saída pode não existir num clone limpo sem os HTMLs versionados.
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

# O config fixa formato, tamanho e escala do PNG do botão de câmera, para
# as imagens do README saírem sempre iguais, sem depender da janela.
fig.write_html(
    OUTPUTS_DIR / "mapa_oferta_rj.html",
    include_plotlyjs="cdn",
    config={
        "toImageButtonOptions": {
            "format": "png",
            "filename": "mapa_oferta_rj",
            "width": 1200,
            "height": 800,
            "scale": 2,
        }
    },
)

# Classificar os municípios nos quadrantes
# Alto é maior ou igual à mediana; baixo é menor que a mediana.
def classificar(linha):
    if linha["vab_per_capita"] >= mediana_vab and linha["unidades_por_10k_hab"] < mediana_oferta:
        return "Serviços altos, oferta baixa"
    elif linha["vab_per_capita"] >= mediana_vab and linha["unidades_por_10k_hab"] >= mediana_oferta:
        return "Serviços altos, oferta alta"
    elif linha["vab_per_capita"] < mediana_vab and linha["unidades_por_10k_hab"] < mediana_oferta:
        return "Serviços baixos, oferta baixa"
    else:
        return "Serviços baixos, oferta alta"


df["quadrante"] = df.apply(classificar, axis=1)

# Scatter de quadrantes: serviços x oferta
# Eixo X em log porque o VAB vai de ~4 mil a ~111 mil: em escala linear,
# três quartos dos municípios embolariam no primeiro sexto do gráfico.
fig_quadrantes = px.scatter(
    df,
    x="vab_per_capita",
    y="unidades_por_10k_hab",
    color="quadrante",
    color_discrete_map={
        "Serviços altos, oferta baixa": "#d62728",
        "Serviços altos, oferta alta": "#4c78a8",
        "Serviços baixos, oferta baixa": "#bab0ac",
        "Serviços baixos, oferta alta": "#9ecae1",
    },
    category_orders={
        "quadrante": [
            "Serviços altos, oferta baixa",
            "Serviços altos, oferta alta",
            "Serviços baixos, oferta alta",
            "Serviços baixos, oferta baixa",
        ]
    },
    log_x=True,
    hover_name="nome_municipio",
    hover_data={
        "quadrante": False,
        "vab_per_capita": ":,.0f",
        "unidades_por_10k_hab": ":.2f",
        "unidades_locais": True,
        "populacao": ":,",
        "densidade_populacional": ":.1f",
        "pib_per_capita": ":,.0f",
    },
    labels={
        "vab_per_capita": "VAB de serviços per capita (R$, escala log)",
        "unidades_por_10k_hab": "Unidades por 10 mil hab.",
        "quadrante": "Quadrante",
        "unidades_locais": "Unidades locais",
        "populacao": "População (2022)",
        "densidade_populacional": "Densidade (hab/km²)",
        "pib_per_capita": "PIB per capita total — contraste (R$)",
    },
    title="Dinamismo de serviços × oferta de esporte e lazer — municípios do RJ",
    template="plotly_white",
)

# Linhas de corte nas medianas. A anotação da vertical vai separada porque
# em eixo logarítmico o Plotly espera a coordenada X já em log10.
fig_quadrantes.add_vline(x=mediana_vab, line_dash="dash")
fig_quadrantes.add_annotation(
    x=math.log10(mediana_vab),
    y=1.02,
    yref="paper",
    text=f"Mediana: R$ {mediana_vab:,.0f}",
    showarrow=False,
    xanchor="left",
)
fig_quadrantes.add_hline(
    y=mediana_oferta,
    line_dash="dash",
    annotation_position="top right",
    annotation_text=f"Mediana: {mediana_oferta:.2f}",
)

# Marcos legíveis no eixo log: sem isso o Plotly rotula 20 mil como "2".
fig_quadrantes.update_xaxes(
    tickvals=[5000, 10000, 20000, 50000, 100000],
    ticktext=["5k", "10k", "20k", "50k", "100k"],
)

fig_quadrantes.update_traces(
    marker=dict(size=10, opacity=0.85, line=dict(width=0.5, color="white"))
)

fig_quadrantes.write_html(
    OUTPUTS_DIR / "quadrantes_rj.html",
    include_plotlyjs="cdn",
    config={
        "toImageButtonOptions": {
            "format": "png",
            "filename": "quadrantes_rj",
            "width": 1200,
            "height": 750,
            "scale": 2,
        }
    },
)

# Barras empilhadas: composição do PIB per capita nos maiores descolamentos
# O restante é indústria, extrativa, agropecuária e impostos líquidos sobre
# produtos — não é royalties, e é por isso que o PIB total não serve como
# medida do mercado local de serviços.
df["diferenca_pib_vab"] = df["pib_per_capita"] - df["vab_per_capita"]
assert (df["pib_per_capita"] >= df["vab_per_capita"]).all(), "Há município com PIB per capita menor que o VAB de serviços"
df["pct_fora_servicos"] = df["diferenca_pib_vab"] / df["pib_per_capita"]

top15_diferenca = (
    df.nlargest(15, "diferenca_pib_vab")[["nome_municipio", "pib_per_capita", "vab_per_capita", "diferenca_pib_vab", "pct_fora_servicos", "populacao"]]
    .sort_values("diferenca_pib_vab")
)

top15_diferenca = top15_diferenca.rename(columns={
    "vab_per_capita": "VAB de serviços",
    "diferenca_pib_vab": "Fora de serviços (indústria, extrativa, agro e impostos)",
    "pib_per_capita": "PIB per capita total (R$)",
    "pct_fora_servicos": "% fora de serviços",
    "populacao": "População (2022)",
})

fig_barras = px.bar(
    top15_diferenca,
    x=["VAB de serviços", "Fora de serviços (indústria, extrativa, agro e impostos)"],
    y="nome_municipio",
    orientation="h",
    hover_name="nome_municipio",
    title=(
        "PIB per capita: serviços × restante — 15 maiores descolamentos no RJ"
        f"<br><sup>Ordenado pela diferença (PIB − VAB de serviços) · "
        f"mediana de serviços per capita nos 92 mun.: R$ {mediana_vab:,.0f}</sup>"
    ),
    template="plotly_white",
    color_discrete_map={
        "VAB de serviços": "#4c78a8",
        "Fora de serviços (indústria, extrativa, agro e impostos)": "#d97706",
    },
    hover_data={
        "nome_municipio": False,
        "PIB per capita total (R$)": ":,.0f",
        "% fora de serviços": ":.1%",
        "População (2022)": ":,",
    },
    labels={
        "value": "R$ per capita",
        "nome_municipio": "",
        "variable": "Parcela",
    },
)

# Formata o valor da parcela no hover, que o Plotly deixaria com decimais.
for trace in fig_barras.data:
    trace.hovertemplate = trace.hovertemplate.replace("%{x}", "%{x:,.0f}")

# Legenda horizontal embaixo: o rótulo longo à direita espremeria as barras.
fig_barras.update_layout(
    yaxis_title="",
    legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="left", x=0, title_text=""),
)

fig_barras.write_html(
    OUTPUTS_DIR / "barras_rj.html",
    include_plotlyjs="cdn",
    config={
        "toImageButtonOptions": {
            "format": "png",
            "filename": "barras_rj",
            "width": 1200,
            "height": 800,
            "scale": 2,
        }
    },
)
