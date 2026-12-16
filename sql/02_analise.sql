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
    ROUND((o.unidades_locais * 10000.0 ) / d.populacao, 2) AS unidades_por_10k_hab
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
