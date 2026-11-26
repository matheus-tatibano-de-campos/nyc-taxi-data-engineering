<div align="center">

# 🚖 NYC Taxi Data Engineering

**Pipeline de Engenharia de Dados para processar e analisar as viagens de táxis amarelos de Nova York, com arquitetura Medallion (Bronze, Silver e Gold).**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Apache Parquet](https://img.shields.io/badge/Parquet-50ABF1?style=for-the-badge&logo=apache&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)

</div>

---

## 📑 Sumário

- [🎯 Objetivo](#-objetivo)
- [🏗️ Arquitetura](#️-arquitetura)
- [🛠️ Tecnologias](#️-tecnologias)
- [📊 Resultados](#-resultados)
- [✅ Qualidade dos dados](#-qualidade-dos-dados)
- [📈 Dashboard Power BI](#-dashboard--power-bi)

---

## 🎯 Objetivo

Construir um pipeline de dados capaz de realizar **ingestão, armazenamento, limpeza, validação, transformação e agregação** de grandes volumes de dados, aplicando boas práticas de Engenharia de Dados.

O projeto utiliza os registros de viagens de **janeiro a março de 2025**, disponibilizados pela NYC Taxi & Limousine Commission.

---

## 🏗️ Arquitetura

O pipeline segue três camadas de processamento:

```mermaid
flowchart LR
    A[(NYC TLC<br/>Parquet mensal)] --> B[🥉 Bronze<br/>Dados brutos]
    B --> C[🥈 Silver<br/>Dados tratados]
    C --> D[🥇 Gold<br/>Dados analíticos]
    D --> E[📈 Power BI]
```

### 🥉 Bronze — Dados brutos

- Ingestão dos arquivos oficiais da NYC Taxi & Limousine Commission.
- Download dos registros mensais em formato Parquet.
- Armazenamento dos dados originais, sem modificações.
- Registro de metadados da ingestão: tamanho, URL e data de download.

### 🥈 Silver — Dados tratados

- Identificação e remoção de registros inválidos.
- Tratamento de campos obrigatórios nulos.
- Validação de tarifas, valores totais, distâncias e duração das viagens.
- Aplicação de regras de qualidade.
- Enriquecimento com a duração da viagem em minutos.
- Armazenamento em arquivos Parquet.

### 🥇 Gold — Dados analíticos

Tabelas agregadas, preparadas para consumo analítico:

| Tabela | Descrição |
|---|---|
| **Daily Metrics** | Indicadores diários de corridas, receita, tarifa média, distância média, duração média e passageiros |
| **Hourly Metrics** | Volume de corridas, receita, tarifa média e duração média por hora |
| **Zone Metrics** | Indicadores de embarques e desembarques por região |
| **Payment Metrics** | Volume de corridas, receita, tarifa média e participação por modalidade de pagamento |

---

## 🛠️ Tecnologias

| Categoria | Ferramentas |
|---|---|
| Linguagem | Python |
| Processamento | Pandas, PyArrow |
| Armazenamento | Parquet |
| Modelagem e análise | SQL |
| Visualização | Power BI |
| Versionamento | Git e GitHub |

---

## 📊 Resultados

**Período analisado:** janeiro a março de 2025.

| Indicador | Resultado |
|---|---:|
| 📥 Registros ingeridos | **11.198.026** |
| 🗑️ Registros removidos na Silver | **812.116** |
| ✅ Registros mantidos na Silver | **10.385.910** |
| 🥇 Registros na Gold | **10.385.885** |
| 💰 Receita total analisada | **US$ 283.155.941,34** |

> [!NOTE]
> A diferença de 25 registros entre a Silver e a Gold corresponde aos registros fora do período analítico definido.

---

## ✅ Qualidade dos dados

Foram implementadas regras para identificar e remover registros com:

| # | Regra |
|:-:|---|
| 1 | Campos obrigatórios nulos |
| 2 | Tarifas iguais ou inferiores a zero |
| 3 | Valores totais iguais ou inferiores a zero |
| 4 | Distâncias iguais ou inferiores a zero |
| 5 | Duração da viagem igual ou inferior a zero |
| 6 | Tarifas superiores a US$ 500 em viagens com duração de até 5 minutos |

Os arquivos Silver também passam por validações de **integridade e consistência** antes da construção da camada Gold.

---

## 📈 Dashboard — Power BI

O dashboard explora os indicadores produzidos pela camada Gold e está dividido em três páginas.

### 1️⃣ Visão Geral

Indicadores principais (total de corridas, receita, tarifa média, distância e duração), evolução diária e distribuição de corridas por horário.

![Visão Geral](screenshots/nyc-taxi-analytics.jpg)

### 2️⃣ Análise Geográfica

Zonas com maior volume de embarques e desembarques.

![Análise Geográfica](screenshots/analise-geografica-de-corridas.jpg)

### 3️⃣ Formas de Pagamento

Participação, receita e tarifa média por modalidade de pagamento.

![Formas de Pagamento](screenshots/formas-de-pagamento.jpg)

---

<div align="center">

Desenvolvido por **[Matheus Tatibano](https://github.com/matheus-tatibano-de-campos)** · 📫 [LinkedIn](https://www.linkedin.com/in/matheus-tatibano/)

</div>
