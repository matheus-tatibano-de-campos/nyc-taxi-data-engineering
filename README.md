NYC Taxi Data Engineering

Pipeline de Engenharia de Dados desenvolvido para processar e analisar registros de viagens de táxis amarelos de Nova York, utilizando uma arquitetura baseada no conceito Medallion  (Bronze, Silver e Gold).


Objetivo

Construir um pipeline de dados capaz de realizar ingestão, armazenamento, limpeza, validação, transformação e agregação de grandes volumes de dados, aplicando boas práticas de Engenharia de Dados.

O projeto utiliza os registros de viagens de janeiro a março de 2025.

Arquitetura

O pipeline segue três camadas de processamento:

Bronze — Dados brutos

Ingestão dos arquivos oficiais da NYC Taxi & Limousine Commission.

Download dos registros mensais em formato Parquet.

Armazenamento dos dados originais sem modificações.

Registro de metadados da ingestão, incluindo tamanho, URL e data de download.

Silver — Dados tratados

Identificação e remoção de registros inválidos.

Tratamento de campos obrigatórios nulos.

Validação de tarifas, valores totais, distâncias e duração das viagens.

Aplicação de regras de qualidade.

Enriquecimento dos dados com a duração da viagem em minutos.

Os dados são armazenados em arquivos Parquet.

Gold — Dados analíticos

Construção de tabelas agregadas, preparadas para consumo analítico:

Daily Metrics: indicadores diários de corridas, receita, tarifa média, distância média, duração média e passageiros.

Hourly Metrics: volume de corridas, receita, tarifa média e duração média por hora.

Zone Metrics: indicadores de embarques e desembarques por região.

Payment Metrics: volume de corridas, receita, tarifa média e participação por modalidade de pagamento.

Tecnologias utilizadas

Python

Pandas

PyArrow

Parquet

SQL (conhecimentos aplicados à análise e modelagem de dados)

Power BI

Git e GitHub

Resultados

Período analisado: janeiro a março de 2025.

Indicador

Resultado

Registros ingeridos

11.198.026

Registros removidos na Silver

812.116

Registros mantidos na Silver

10.385.910

Registros na Gold

10.385.885

Receita total analisada

US$ 283.155.941,34

A diferença de 25 registros entre a Silver e a Gold corresponde aos registros fora do período analítico definido.

Qualidade dos dados

Foram implementadas regras para identificar e remover registros com:

Campos obrigatórios nulos.

Tarifas iguais ou inferiores a zero.

Valores totais iguais ou inferiores a zero.

Distâncias iguais ou inferiores a zero.

Duração da viagem igual ou inferior a zero.

Tarifas superiores a US$ 500 em viagens com duração de até 5 minutos.

Os arquivos Silver também passam por validações de integridade e consistência antes da construção da camada Gold.

Dashboard — Power BI

O dashboard foi desenvolvido para explorar os indicadores produzidos pela camada Gold, dividido em três páginas:

Visão Geral: evolução diária das corridas e receitas, indicadores gerais e distribuição por horário.

Análise Geográfica: distribuição de embarques e desembarques por região e zonas com maior volume de viagens.

Formas de Pagamento: participação, receita e tarifa média por modalidade de pagamento.