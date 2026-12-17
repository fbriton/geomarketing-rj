# Geomarketing RJ — Esporte, Recreação e Lazer

Análise dos 92 municípios do Rio de Janeiro para identificar onde a oferta formal de esporte, recreação e lazer parece baixa para o tamanho e o dinamismo local. O projeto usa dados do IBGE/SIDRA, Python com pandas e SQLite.

**Status:** consultas exploratórias prontas; mapa, gráfico e front-end ainda em desenvolvimento.

## Pergunta

**Quais municípios do RJ têm menos unidades formais de esporte, recreação e lazer do que o esperado para sua população, densidade e dinamismo do setor de serviços?**

Para responder, comparei os municípios sem usar o PIB total como medida do mercado local. Em lugares ligados ao petróleo ou a grandes indústrias, o PIB pode ser muito alto sem representar a renda ou o consumo de quem mora ali.

## Principais achados até agora

- Usando médias como corte, apenas Duque de Caxias apareceu como possível vácuo comercial. Ele também aparece na versão por medianas, o que torna esse caso mais robusto.
- Usando medianas, 13 municípios passaram no filtro. A lista é mais ampla, mas alguns casos exigem cautela porque o VAB de serviços também pode refletir atividades ligadas à indústria ou ao petróleo.
- Apenas Rio das Flores e São José de Ubá têm zero unidades formais registradas. São municípios pequenos e pouco densos, então isso não indica, sozinho, uma grande oportunidade comercial.

## Dados

Usei três tabelas do IBGE/SIDRA, sempre para os 92 municípios do Rio de Janeiro:

| Tabela | Ano | O que usei |
|---|---:|---|
| SIDRA 4714 | 2022 | População residente e área territorial |
| SIDRA 5938 | 2021 | PIB e VAB de serviços |
| SIDRA 6450 | 2021 | Unidades locais formais de esporte, recreação e lazer |

Como a população é de 2022 e os dados econômicos e de oferta são de 2021, os indicadores per capita são aproximações entre anos vizinhos.

A oferta considerada é a das unidades locais formais da Divisão 93 da CNAE. Portanto, o projeto não mede toda a oferta existente: espaços públicos, informais ou registrados em outros CNAEs ficam fora dessa contagem.

## Como comparei os municípios

- **PIB total fora da medida de mercado:** não usei o PIB total porque, em municípios com grandes enclaves industriais, ele pode ser muito alto sem significar que a população tenha renda ou poder de compra proporcionalmente altos.
- **VAB de serviços per capita:** usei esse indicador como aproximação do dinamismo dos serviços no município. Ele representa o valor adicionado gerado pelas atividades de serviços, dividido pela população residente. Isso reduz a influência direta dos grandes enclaves industriais, embora não elimine toda a distorção, porque parte dos serviços também pode atender à indústria.
- **Unidades por 10 mil habitantes:** calculei essa taxa para comparar municípios de tamanhos diferentes. O número bruto tende a ser maior nos municípios mais populosos; a taxa mostra quanta oferta existe em relação à população. A escala de 10 mil também deixa os valores mais fáceis de ler do que unidades por habitante.
- **Densidade populacional:** ela mostra quantos habitantes existem, em média, por km² do município e ajuda a diferenciar lugares onde a população está mais concentrada daqueles em que ela está espalhada por uma área maior. Como é uma média de todo o território municipal, não mostra exatamente onde as pessoas estão concentradas dentro do município.

## Indicadores

| Indicador | Cálculo | Leitura |
|---|---|---|
| `densidade_populacional` | `populacao / area_km2` | Habitantes por km² |
| `pib_per_capita` | `(pib_mil * 1000) / populacao` | PIB por habitante, em reais |
| `vab_per_capita` | `(vab_servicos_mil * 1000) / populacao` | VAB de serviços por habitante, em reais |
| `unidades_por_10k_hab` | `(unidades_locais * 10000) / populacao` | Unidades formais por 10 mil habitantes |
| `diferenca_pib_vab` | `pib_per_capita - vab_per_capita` | Parte do PIB per capita fora do VAB de serviços |

## O que encontrei

### 1. O PIB descola do mercado local nos polos industriais e de petróleo

Na consulta de descolamento, os maiores valores de PIB per capita menos VAB de serviços per capita apareceram em municípios ligados ao petróleo e gás ou a grandes polos industriais, como Saquarema, Maricá, Quissamã, Porto Real e Itatiaia. Em Saquarema, por exemplo, o PIB per capita foi de aproximadamente R$ 470.954, contra R$ 100.068 de VAB de serviços per capita. Isso mostra que grande parte da produção atribuída a esses municípios está fora dos serviços e que o PIB total seria uma medida ruim do mercado local.

### 2. A média esconde quase todos os candidatos; a mediana abre a lista

Para procurar possíveis vácuos comerciais, filtrei municípios com densidade e VAB de serviços per capita acima do corte, mas unidades formais por 10 mil habitantes abaixo dele. Rodei o filtro de dois jeitos, com médias simples e com medianas:

| Indicador | Média | Mediana |
|---|---:|---:|
| Densidade populacional (hab/km²) | 682 | 109 |
| VAB de serviços per capita | R$ 17.950 | R$ 10.664 |
| Unidades formais por 10 mil habitantes | 2,84 | 2,71 |

Com médias, apenas **Duque de Caxias** passou nos três filtros, porque poucos municípios extremos puxam as médias de densidade e VAB para cima. Com medianas, **13 municípios** passaram, nesta ordem de VAB de serviços per capita: Maricá, Itaguaí, Porto Real, Seropédica, Duque de Caxias, Campos dos Goytacazes, Barra Mansa, Queimados, Araruama, São Pedro da Aldeia, Barra do Piraí, Itaboraí e Nova Iguaçu.

Mantive as duas versões como análise de sensibilidade. Duque de Caxias aparece nas duas, o que torna esse caso mais robusto; a mediana produz uma lista mais ampla de candidatos, mas não prova que todos estejam subatendidos. Alguns, como Maricá, Itaguaí e Porto Real, exigem leitura cautelosa porque o VAB de serviços pode refletir atividades ligadas à indústria ou ao petróleo.

### 3. Só dois municípios têm oferta formal zerada, e são pequenos

| Município | População | Densidade (hab/km²) | VAB de serviços per capita | Unidades formais |
|---|---:|---:|---:|---:|
| Rio das Flores | 8.954 | 18,70 | R$ 6.902 | 0 |
| São José de Ubá | 7.070 | 28,32 | R$ 5.927 | 0 |

Isso não significa necessariamente que não existam espaços de esporte e lazer nesses lugares, mas apenas que não há unidades formais da Divisão 93 do CNAE registradas neles. A demanda local pode ser atendida por espaços públicos ou informais, ou pelos municípios vizinhos. Por isso, oferta formal zerada, sozinha, não indica uma grande oportunidade comercial.

## Limitações

Ainda não consigo concluir quais municípios seriam os melhores para abrir uma unidade local. As consultas atuais são exploratórias: elas usam filtros por média e mediana para encontrar candidatos, mas ainda não estimam uma oferta esperada para cada município nem provam que abrir uma unidade em um deles seria viável.

Também ficam fora desta etapa fatores como custos de abertura e operação, oferta informal ou pública, localização dentro do município, renda e demanda direta dos moradores e deslocamentos para municípios vizinhos.

Outras limitações importantes:

- O VAB de serviços é uma aproximação do dinamismo local, não uma medida direta de consumo ou poder de compra. Ele também inclui serviços ligados à indústria e a própria Divisão 93.
- A oferta é apenas a formal e registrada na Divisão 93 da CNAE.
- Os dados econômicos e de oferta são de 2021, enquanto população e área são de 2022.
- A densidade é uma média de todo o território municipal e não mostra a concentração da população dentro dele.
- Em municípios pequenos, poucas unidades a mais ou a menos mudam bastante a taxa por 10 mil habitantes.
- O cálculo manual da mediana no SQLite usa `LIMIT 2 OFFSET 45`, assumindo exatamente 92 municípios sem valores nulos.

## Próximos passos

- [ ] Baixar a lista oficial dos 92 municípios e a malha GeoJSON pela API do IBGE
- [ ] Criar um mapa coroplético dos municípios
- [ ] Criar um gráfico de demanda aproximada por proxies versus oferta formal
- [ ] Escrever o diagnóstico regional a partir dos resultados
- [ ] Criar o front-end do projeto

## Estrutura do projeto

```text
.
├── data/
│   ├── raw/          # CSVs baixados do IBGE/SIDRA
│   └── processed/    # banco SQLite gerado pela ingestão
├── sql/
│   ├── 01_schema.sql
│   └── 02_analise.sql
├── src/
│   └── ingestao.py
├── .gitignore
├── README.md
└── requirements.txt
```

O banco em `data/processed/` é gerado localmente e não faz parte do repositório.

## Como executar

Pré-requisitos:

- Python 3
- SQLite (`sqlite3` no terminal)

Instale a dependência do pipeline:

```bash
python3 -m pip install -r requirements.txt
```

Depois, a partir da raiz do projeto, rode a ingestão para gerar o banco:

```bash
python3 src/ingestao.py
```

Depois, execute as consultas de análise:

```bash
sqlite3 -header -column data/processed/geomarketing.db < sql/02_analise.sql
```
