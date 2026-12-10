# 🥬 Gestão Inteligente de Compras no Food Service: Heurística Gulosa para Reequilíbrio de Cardápios Flutuantes

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B?logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Pipeline-150458?logo=pandas&logoColor=white)
![Status](https://img.shields.io/badge/Status-Conclu%C3%ADdo-brightgreen)

> **Projeto Final — Disciplina de Ciência de Dados**  
> **Instituição:** Instituto Federal de Educação, Ciência e Tecnologia do Sul de Minas Gerais (IFSULDEMINAS) – *Campus* Machado  
> **Professor Orientador:** Dr. Emerson A. Carvalho  
> **Autores:** Juliano Gregório & Viviane Pereira  

---

## 🔗 Acesso Rápido às Entregas

* **📊 Dashboard Interativo (Streamlit Cloud):** [`Gestão Inteligente de Compras no Food Service`](https://ceagesp-foodservice.streamlit.app)
* **📓 Notebook Analítico Completo:** [`ceasa-prohort.ipynb`](./ceasa-prohort.ipynb)

---

## 🎯 Contextualização e Objetivo do Projeto

Operações de *food service* institucional e comercial (como restaurantes universitários, cozinhas industriais, buffets a quilo e marmitarias corporativas) enfrentam forte compressão de margens devido à alta volatilidade nos preços atacadistas de hortifrutigranjeiros (**CEASA/PROHORT**), frequentemente impulsionada por choques climáticos e gargalos logísticos.

Este projeto desenvolve um pipeline completo de Ciência de Dados — da coleta automatizada à tomada de decisão interativa — aplicando uma **Arquitetura de Otimização em Dupla Camada**:
1. **Camada 1 (Intra-Insumo):** Seleção automática da variedade comercial de menor custo por quilograma para cada ingrediente genérico solicitado nas fichas técnicas.
2. **Camada 2 (Inter-Insumos — Heurística Gulosa):** Monitoramento estatístico via **$Z\text{-Score}$** para detectar picos anômalos de preços e recomendar substituições funcionais dentro do mesmo **grupo de equivalência culinária** (baseado nas diretrizes da cartilha *Cardápios da Alimentação Escolar – Educação Básica / SEE-MG*), preservando 100% da variedade nutricional da refeição.

---

## 🏗️ Arquitetura do Pipeline de Dados

O fluxo de engenharia e ciência de dados foi estruturado seguindo o paradigma de camadas (*Medallion Architecture*):

1. **Coleta Automatizada (`Web Scraping`):** Extração via requisições HTTP POST (`requests` + `BeautifulSoup`) dos boletins diários da **CEAGESP** nas categorias *Legumes*, *Verduras* e *Frutas*, consolidando **16.306 registros brutos** ao longo de **39 pregões** (`cotacoes_ceagesp.csv`).
2. **Higienização Estrutural (`Camada Silver`):** Normalização monetária para $\text{R\$/kg}$, preservação de variedades comerciais e origem importada, consolidação diária de calibres pela mediana, filtro de continuidade histórica ($\ge 50\%$ dos pregões) e remoção de *outliers* extremos via critério de Tukey ($Q_3 + 3 \times \text{IQR}$), resultando em **8.583 registros tratados** (`cotacoes_ceagesp_higienizado.csv`).
3. **Filtragem de Escopo e Camada 1 (`Camada Gold`):** Cruzamento com os **53 ingredientes genéricos** das preparações oficiais da cartilha SEE-MG, categorizados em **6 grupos culinários funcionais** (*Raízes e Tubérculos*, *Legumes de Cozimento e Refogado*, *Saladas e Bases Aromáticas*, *Folhosas e Inflorescências*, *Temperos Verdes* e *Frutas de Sobremesa e Lanche*), gerando **2.067 registros consolidados** (`cotacoes_escopo_camada1.csv`).
4. **Modelagem Operacional e Simulação:** Avaliação de um cardápio semanal de **5 preparos oficiais** (público adulto/EJA) em escala de **500 refeições/dia** sob horizonte de compra quinzenal (**10 dias úteis / 5.000 refeições**).

---

## 📈 Principais Resultados Obtidos

Na simulação de referência (pregão de `07/12/2026`, gatilho estatístico $Z > 1,0$):
* **Custo da Cesta Estática (Cardápio Original):** `R$ 3.595,69`
* **Custo da Cesta Dinâmica (Heurística Gulosa):** `R$ 2.836,44`
* **Economia Quinzenal Direta:** **`R$ 759,25` (`21,12%` de redução)**
* **Projeção de Economia Anual (26 ciclos):** **`R$ 19.740,50`**
* **Intervenção Cirúrgica:** Apenas **6 das 23 ocorrências** de insumos sofreram substituição (itens em pico real de preço, como *Inhame* substituído por *Mandioca* e *Cenoura* por *Milho Verde*), mantendo intactas todas as preparações cujos insumos operavam em normalidade estatística.

---

## 📂 Estrutura do Repositório

```text
├── app.py                                   # Aplicação principal do Dashboard Interativo (Streamlit)
├── requirements.txt                         # Dependências Python para deploy no Streamlit Cloud
├── ceasa-prohort.ipynb                      # Notebook Colab com todo o pipeline (Scraping, ETL, Modelagem e Gráficos)
├── cotacoes_ceagesp.csv                     # Base bruta coletada via Web Scraping (Camada Bronze)
├── cotacoes_ceagesp_higienizado.csv         # Base limpa e normalizada em R$/kg (Camada Silver)
├── cotacoes_escopo_camada1.csv              # Base filtrada no escopo do cardápio com melhor variedade/dia (Camada Gold)
├── lista_compras_otimizada_quinzenal.csv    # Saída consolidada da lista de compras gerada pela Heurística Gulosa
└── README.md                                # Documentação técnica do projeto
