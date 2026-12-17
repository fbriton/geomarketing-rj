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
