PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS municipios (
    codigo_ibge INTEGER PRIMARY KEY,
    nome_municipio TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS demografia (
    codigo_ibge INTEGER NOT NULL,
    ano INTEGER NOT NULL,
    populacao INTEGER NOT NULL CHECK (populacao > 0),
    area_km2 REAL NOT NULL CHECK (area_km2 > 0),
    PRIMARY KEY (codigo_ibge, ano),
    FOREIGN KEY (codigo_ibge) REFERENCES municipios (codigo_ibge)
);

CREATE TABLE IF NOT EXISTS economia (
    codigo_ibge INTEGER NOT NULL,
    ano INTEGER NOT NULL,
    pib_mil REAL NOT NULL CHECK (pib_mil > 0),
    vab_servicos_mil REAL NOT NULL CHECK (vab_servicos_mil > 0),
    PRIMARY KEY (codigo_ibge, ano),
    FOREIGN KEY (codigo_ibge) REFERENCES municipios (codigo_ibge)
);

CREATE TABLE IF NOT EXISTS oferta_esporte (
    codigo_ibge INTEGER NOT NULL,
    ano INTEGER NOT NULL,
    unidades_locais INTEGER NOT NULL CHECK (unidades_locais >= 0),
    PRIMARY KEY (codigo_ibge, ano),
    FOREIGN KEY (codigo_ibge) REFERENCES municipios (codigo_ibge)
);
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