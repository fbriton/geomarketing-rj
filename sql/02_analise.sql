DROP VIEW IF EXISTS vw_panoramarj;

CREATE VIEW vw_panoramarj AS
SELECT
    m.codigo_ibge,
    m.nome_municipio,
    d.ano AS ano_demografia,
    d.populacao,
    d.area_km2,
    e.ano AS ano_economia,
    e.pib_mil,
    e.vab_servicos_mil,
    o.ano AS ano_oferta,
    o.unidades_locais,
    ROUND((d.populacao * 1.0) / d.area_km2, 2) AS densidade_populacional,
    ROUND((e.pib_mil * 1000.0) / d.populacao, 2) AS pib_per_capita,
    ROUND((e.vab_servicos_mil * 1000.0) / d.populacao, 2) AS vab_per_capita,
    ROUND((o.unidades_locais * 10000.0) / d.populacao, 2) AS unidades_por_10k_hab
FROM municipios AS m
LEFT JOIN demografia AS d
    ON d.codigo_ibge = m.codigo_ibge
    AND d.ano = 2022
LEFT JOIN economia AS e
    ON e.codigo_ibge = m.codigo_ibge
    AND e.ano = 2021
LEFT JOIN oferta_esporte AS o
    ON o.codigo_ibge = m.codigo_ibge
    AND o.ano = 2021;

-- 1. Descolamento
-- Municípios com maior diferença entre PIB per capita e VAB de serviços per capita
SELECT
    nome_municipio,
    pib_per_capita,
    vab_per_capita,
    ROUND(pib_per_capita - vab_per_capita, 2) AS diferenca_pib_vab
FROM vw_panoramarj
ORDER BY diferenca_pib_vab DESC
LIMIT 10;

-- 2. Vácuo comercial
-- Municípios com demanda aparente alta e oferta formal baixa.
-- Médias simples dos 92 municípios, sem ponderar por população.
SELECT
    nome_municipio,
    densidade_populacional,
    vab_per_capita,
    populacao,
    unidades_locais,
    unidades_por_10k_hab
FROM vw_panoramarj
WHERE vab_per_capita > (SELECT AVG(vab_per_capita) FROM vw_panoramarj)
  AND densidade_populacional > (SELECT AVG(densidade_populacional) FROM vw_panoramarj)
  AND unidades_por_10k_hab < (SELECT AVG(unidades_por_10k_hab) FROM vw_panoramarj)
ORDER BY vab_per_capita DESC;

-- 2b. Vácuo comercial com medianas
-- A mediana reduz a influência dos extremos de densidade e VAB sobre o ponto de corte
-- O OFFSET 45 assume exatamente 92 municípios sem nulos, porque pega o 46º e o 47º valores ordenados
SELECT
    nome_municipio,
    densidade_populacional,
    vab_per_capita,
    populacao,
    unidades_locais,
    unidades_por_10k_hab
FROM vw_panoramarj
WHERE vab_per_capita > (
        SELECT AVG(vab_per_capita)
        FROM (
            SELECT vab_per_capita
            FROM vw_panoramarj
            ORDER BY vab_per_capita
            LIMIT 2 OFFSET 45
        )
    )
  AND densidade_populacional > (
        SELECT AVG(densidade_populacional)
        FROM (
            SELECT densidade_populacional
            FROM vw_panoramarj
            ORDER BY densidade_populacional
            LIMIT 2 OFFSET 45
        )
    )
  AND unidades_por_10k_hab < (
        SELECT AVG(unidades_por_10k_hab)
        FROM (
            SELECT unidades_por_10k_hab
            FROM vw_panoramarj
            ORDER BY unidades_por_10k_hab
            LIMIT 2 OFFSET 45
        )
    )
ORDER BY vab_per_capita DESC;

-- 3. Zero unidades formais
-- Nenhuma unidade formal significa apenas que não há estabelecimento formal da CNAE 93 no dado
SELECT
    nome_municipio,
    populacao,
    densidade_populacional,
    vab_per_capita,
    unidades_locais
FROM vw_panoramarj
WHERE unidades_locais IS NULL OR unidades_locais = 0
ORDER BY populacao DESC;
