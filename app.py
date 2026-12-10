import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ==============================================================================
# CONFIGURAÇÃO DA PÁGINA
# ==============================================================================
st.set_page_config(
    page_title="Otimizador de Compras Food Service | CEAGESP",
    page_icon="🥬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# CARREGAMENTO DE DADOS (COM CACHE PARA ALTA PERFORMANCE)
# ==============================================================================
@st.cache_data
def carregar_dados():
    df_c1 = pd.read_csv("cotacoes_escopo_camada1.csv", sep=";", encoding="utf-8-sig")
    df_c1["data"] = pd.to_datetime(df_c1["data"])

    try:
        df_silver = pd.read_csv("cotacoes_ceagesp_higienizado.csv", sep=";", encoding="utf-8-sig")
        df_silver["data"] = pd.to_datetime(df_silver["data"])
    except FileNotFoundError:
        df_silver = pd.DataFrame()

    return df_c1, df_silver

df_c1, df_silver = carregar_dados()

# ==============================================================================
# FICHA TÉCNICA BASE (CARTILHA SEE-MG - PÚBLICO ADULTO/EJA)
# ==============================================================================
FICHA_CARDAPIO = [
    # Segunda-feira (Cardápio 1 - Arroz à Grega + Fruta)
    ("1. Segunda", "Arroz à Grega + Fruta", "LEGUMES DE COZIMENTO E REFOGADO", "CENOURA", 0.020),
    ("1. Segunda", "Arroz à Grega + Fruta", "LEGUMES DE COZIMENTO E REFOGADO", "VAGEM", 0.015),
    ("1. Segunda", "Arroz à Grega + Fruta", "SALADAS E BASES AROMÁTICAS", "PIMENTÃO", 0.005),
    ("1. Segunda", "Arroz à Grega + Fruta", "TEMPEROS VERDES", "SALSA", 0.002),
    ("1. Segunda", "Arroz à Grega + Fruta", "FRUTAS DE SOBREMESA E LANCHE", "MAÇÃ", 0.100),

    # Terça-feira (Cardápio 29 - Escondidinho de Inhame + Salada Verde)
    ("2. Terça", "Escondidinho de Inhame + Salada", "RAÍZES E TUBÉRCULOS", "INHAME", 0.120),
    ("2. Terça", "Escondidinho de Inhame + Salada", "SALADAS E BASES AROMÁTICAS", "TOMATE", 0.020),
    ("2. Terça", "Escondidinho de Inhame + Salada", "TEMPEROS VERDES", "CEBOLINHA", 0.002),
    ("2. Terça", "Escondidinho de Inhame + Salada", "FOLHOSAS E INFLORESCÊNCIAS", "ALFACE", 0.025),

    # Quarta-feira (Cardápio 52 - Feijão Tropeiro com Couve + Laranja)
    ("3. Quarta", "Feijão Tropeiro com Couve + Laranja", "FOLHOSAS E INFLORESCÊNCIAS", "COUVE", 0.035),
    ("3. Quarta", "Feijão Tropeiro com Couve + Laranja", "TEMPEROS VERDES", "SALSA", 0.002),
    ("3. Quarta", "Feijão Tropeiro com Couve + Laranja", "FRUTAS DE SOBREMESA E LANCHE", "LARANJA", 0.120),

    # Quinta-feira (Cardápio 72 - Sopa Minestrone + Fruta)
    ("4. Quinta", "Sopa Minestrone + Fruta", "RAÍZES E TUBÉRCULOS", "MANDIOQUINHA", 0.050),
    ("4. Quinta", "Sopa Minestrone + Fruta", "LEGUMES DE COZIMENTO E REFOGADO", "ABOBRINHA", 0.025),
    ("4. Quinta", "Sopa Minestrone + Fruta", "LEGUMES DE COZIMENTO E REFOGADO", "BETERRABA", 0.025),
    ("4. Quinta", "Sopa Minestrone + Fruta", "FOLHOSAS E INFLORESCÊNCIAS", "REPOLHO", 0.020),
    ("4. Quinta", "Sopa Minestrone + Fruta", "FRUTAS DE SOBREMESA E LANCHE", "BANANA", 0.100),

    # Sexta-feira (Cardápios 21/82 - Carne c/ Abóbora + Salada Crua + Salada de Frutas)
    ("5. Sexta", "Carne c/ Abóbora + Salada de Frutas", "LEGUMES DE COZIMENTO E REFOGADO", "ABÓBORA", 0.060),
    ("5. Sexta", "Carne c/ Abóbora + Salada de Frutas", "SALADAS E BASES AROMÁTICAS", "TOMATE", 0.025),
    ("5. Sexta", "Carne c/ Abóbora + Salada de Frutas", "SALADAS E BASES AROMÁTICAS", "PEPINO", 0.020),
    ("5. Sexta", "Carne c/ Abóbora + Salada de Frutas", "FRUTAS DE SOBREMESA E LANCHE", "MAMÃO", 0.050),
    ("5. Sexta", "Carne c/ Abóbora + Salada de Frutas", "FRUTAS DE SOBREMESA E LANCHE", "BANANA", 0.050),
    ("5. Sexta", "Carne c/ Abóbora + Salada de Frutas", "FRUTAS DE SOBREMESA E LANCHE", "MANGA", 0.050),
]

# ==============================================================================
# SIDEBAR — CONTROLES INTERATIVOS DO USUÁRIO
# ==============================================================================
st.sidebar.title("⚙️ Parâmetros da Simulação")
st.sidebar.markdown("Ajuste os critérios operacionais e estatísticos para recalcular a cesta de compras em tempo real:")

datas_disponiveis = sorted(df_c1["data"].unique(), reverse=True)
datas_formatadas = {pd.Timestamp(d).strftime("%d/%m/%Y"): d for d in datas_disponiveis}

data_selecionada_str = st.sidebar.selectbox(
    "📅 Data do Pregão (CEAGESP):",
    options=list(datas_formatadas.keys()),
    index=0
)
data_compra = datas_formatadas[data_selecionada_str]

refeicoes_dia = st.sidebar.slider(
    "🍽️ Refeições por Dia (Adultos):",
    min_value=100,
    max_value=2000,
    value=500,
    step=50
)

semanas_ciclo = st.sidebar.slider(
    "🗓️ Horizonte de Compra (Semanas):",
    min_value=1,
    max_value=4,
    value=2,
    step=1,
    help="2 semanas = 10 dias úteis (2 execuções de cada preparo semanal)."
)

limiar_zscore = st.sidebar.slider(
    "📈 Gatilho Estatístico de Alta (Z-Score):",
    min_value=0.5,
    max_value=2.5,
    value=1.0,
    step=0.1,
    help="Insumos com Z-Score acima deste valor são classificados em pico de preço."
)

dias_todos = ["1. Segunda", "2. Terça", "3. Quarta", "4. Quinta", "5. Sexta"]
dias_selecionados = st.sidebar.multiselect(
    "📋 Dias da Semana no Cardápio:",
    options=dias_todos,
    default=dias_todos
)

evitar_duplicidade = st.sidebar.checkbox(
    "🥗 Evitar repetição de ingredientes no mesmo dia",
    value=True
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "**Projeto Ciência de Dados**\n\n"
    "IFSULDEMINAS - Campus Machado\n\n"
    "Alunos: Juliano Gregório & Viviane Pereira\n\n"
    "Prof.: Dr. Emerson A. Carvalho"
)

# ==============================================================================
# MOTOR ANALÍTICO: DETECÇÃO DE PICOS + HEURÍSTICA GULOSA (CAMADA 2)
# ==============================================================================
df_cardapio = pd.DataFrame(
    FICHA_CARDAPIO,
    columns=["dia_semana", "preparacao", "grupo_equivalencia", "grupo_base", "per_capita_kg"]
)
df_cardapio = df_cardapio[df_cardapio["dia_semana"].isin(dias_selecionados)].copy()
df_cardapio["demanda_ciclo_kg"] = df_cardapio["per_capita_kg"] * refeicoes_dia * semanas_ciclo

# Estatísticas históricas até a data selecionada (evitando vazamento de dados futuros)
df_hist_ate_data = df_c1[df_c1["data"] <= data_compra]
stats_hist = (
    df_hist_ate_data
    .groupby(["grupo_equivalencia", "grupo_base"], as_index=False)
    .agg(
        media_hist=("preco_efetivo_kg", "mean"),
        std_hist=("preco_efetivo_kg", "std")
    )
)

df_mercado_dia = (
    df_c1[df_c1["data"] == data_compra]
    .merge(stats_hist, on=["grupo_equivalencia", "grupo_base"], how="left")
)
df_mercado_dia["z_score"] = (
    (df_mercado_dia["preco_efetivo_kg"] - df_mercado_dia["media_hist"]) /
    df_mercado_dia["std_hist"].replace(0, np.nan)
).fillna(0)
df_mercado_dia["em_alta"] = df_mercado_dia["z_score"] > limiar_zscore

def rodar_heuristica_gulosa(df_plano, df_cotacoes_dia, nao_repetir=True):
    if df_plano.empty:
        return pd.DataFrame()

    resultados = []
    for dia, grupo_dia in df_plano.groupby("dia_semana", sort=False):
        insumos_no_dia = set(grupo_dia["grupo_base"].tolist())

        grupo_ordenado = grupo_dia.merge(
            df_cotacoes_dia[[
                "grupo_equivalencia", "grupo_base", "variedade_escolhida",
                "preco_efetivo_kg", "media_hist", "z_score", "em_alta"
            ]],
            on=["grupo_equivalencia", "grupo_base"],
            how="left"
        ).sort_values(by=["em_alta", "preco_efetivo_kg"], ascending=[False, False])

        for _, row in grupo_ordenado.iterrows():
            orig_base = row["grupo_base"]
            orig_var = row["variedade_escolhida"]
            orig_preco = row["preco_efetivo_kg"]
            qtd_kg = row["demanda_ciclo_kg"]
            custo_orig = orig_preco * qtd_kg

            final_base = orig_base
            final_var = orig_var
            final_preco = orig_preco
            status = "NORMAL (Mantido)"

            if row["em_alta"]:
                filtro_cand = (
                    (df_cotacoes_dia["grupo_equivalencia"] == row["grupo_equivalencia"]) &
                    (~df_cotacoes_dia["em_alta"]) &
                    (df_cotacoes_dia["preco_efetivo_kg"] < orig_preco)
                )
                if nao_repetir:
                    filtro_cand = filtro_cand & (~df_cotacoes_dia["grupo_base"].isin(insumos_no_dia))

                candidatos = df_cotacoes_dia[filtro_cand].sort_values("preco_efetivo_kg", ascending=True)

                if not candidatos.empty:
                    melhor_sub = candidatos.iloc[0]
                    final_base = melhor_sub["grupo_base"]
                    final_var = melhor_sub["variedade_escolhida"]
                    final_preco = melhor_sub["preco_efetivo_kg"]
                    status = f"PICO (Z={row['z_score']:.2f}) → Substituído"

                    insumos_no_dia.discard(orig_base)
                    insumos_no_dia.add(final_base)
                else:
                    status = f"PICO (Z={row['z_score']:.2f}) → Sem substituto viável"

            custo_final = final_preco * qtd_kg
            economia = custo_orig - custo_final

            resultados.append({
                "Dia da Semana": dia,
                "Preparação": row["preparacao"],
                "Grupo Culinário": row["grupo_equivalencia"],
                "Insumo Original": orig_base,
                "Variedade Original": orig_var,
                "Preço Orig. (R$/kg)": round(orig_preco, 2),
                "Z-Score": round(row["z_score"], 2),
                "Decisão": status,
                "Insumo Final": final_base,
                "Variedade Final (Camada 1)": final_var,
                "Preço Final (R$/kg)": round(final_preco, 2),
                "Demanda (kg)": round(qtd_kg, 2),
                "Custo Original (R$)": round(custo_orig, 2),
                "Custo Otimizado (R$)": round(custo_final, 2),
                "Economia (R$)": round(economia, 2)
            })

    return pd.DataFrame(resultados).sort_values(["Dia da Semana", "Grupo Culinário"]).reset_index(drop=True)

df_res = rodar_heuristica_gulosa(df_cardapio, df_mercado_dia, evitar_duplicidade)

# ==============================================================================
# ÁREA PRINCIPAL — CABEÇALHO E KPIS
# ==============================================================================
st.title("🥬 Gestão Inteligente de Compras no Food Service")
st.markdown(
    f"**Heurística Gulosa em Dupla Camada aplicada às cotações atacadistas da CEAGESP** | "
    f"Pregão de referência: **{data_selecionada_str}** | "
    f"Escala: **{refeicoes_dia * len(dias_selecionados) * semanas_ciclo:,} refeições** no ciclo."
)

if df_res.empty:
    st.warning("Selecione pelo menos um dia da semana na barra lateral para visualizar a simulação.")
    st.stop()

custo_total_orig = df_res["Custo Original (R$)"].sum()
custo_total_otim = df_res["Custo Otimizado (R$)"].sum()
economia_total = custo_total_orig - custo_total_otim
economia_pct = (economia_total / custo_total_orig * 100) if custo_total_orig > 0 else 0
qtd_trocas = df_res["Decisão"].str.contains("→ Substituído").sum()
ciclos_ano = 52 / semanas_ciclo

col1, col2, col3, col4 = st.columns(4)
col1.metric("💰 Custo Cesta Original", f"R$ {custo_total_orig:,.2f}")
col2.metric(
    "✅ Custo Cesta Otimizada",
    f"R$ {custo_total_otim:,.2f}",
    delta=f"-R$ {economia_total:,.2f} (-{economia_pct:.1f}%)",
    delta_color="normal"
)
col3.metric("🔄 Substituições Realizadas", f"{qtd_trocas} de {len(df_res)} itens")
col4.metric("📅 Projeção Economia Anual", f"R$ {economia_total * ciclos_ano:,.2f}")

st.markdown("---")

# ==============================================================================
# ABAS DE NAVEGAÇÃO
# ==============================================================================
tab1, tab2, tab3 = st.tabs([
    "📊 Visão Executiva & Gráficos",
    "🛒 Decisões da Heurística & Lista de Compras",
    "📈 Explorador de Séries Históricas (CEAGESP)"
])

with tab1:
    c_left, c_right = st.columns([1.3, 1])

    with c_left:
        st.subheader("Comparativo de Custo por Dia da Semana")
        df_dias = (
            df_res.groupby("Dia da Semana", as_index=False)[["Custo Original (R$)", "Custo Otimizado (R$)"]]
            .sum()
        )
        df_dias_melt = df_dias.melt(
            id_vars="Dia da Semana",
            value_vars=["Custo Original (R$)", "Custo Otimizado (R$)"],
            var_name="Cenário",
            value_name="Custo (R$)"
        )
        fig_bar = px.bar(
            df_dias_melt,
            x="Dia da Semana",
            y="Custo (R$)",
            color="Cenário",
            barmode="group",
            text_auto=".2f",
            color_discrete_map={
                "Custo Original (R$)": "#d95f02",
                "Custo Otimizado (R$)": "#1b9e77"
            }
        )
        fig_bar.update_layout(height=400, legend_title_text="", xaxis_title="")
        st.plotly_chart(fig_bar, use_container_width=True)

    with c_right:
        st.subheader("Economia Gerada por Grupo Culinário")
        df_grupos = (
            df_res.groupby("Grupo Culinário", as_index=False)["Economia (R$)"]
            .sum()
            .sort_values("Economia (R$)", ascending=True)
        )
        fig_hbar = px.bar(
            df_grupos,
            x="Economia (R$)",
            y="Grupo Culinário",
            orientation="h",
            text_auto=".2f",
            color_discrete_sequence=["#1b9e77"]
        )
        fig_hbar.update_layout(height=400, yaxis_title="")
        st.plotly_chart(fig_hbar, use_container_width=True)

with tab2:
    st.subheader("1. Auditoria das Decisões por Preparação (Camada 1 + Camada 2)")
    st.dataframe(df_res, use_container_width=True, hide_index=True)

    st.subheader("2. Lista Consolidada de Compras para o Ciclo")
    df_lista = (
        df_res
        .groupby(["Grupo Culinário", "Insumo Final", "Variedade Final (Camada 1)", "Preço Final (R$/kg)"], as_index=False)
        .agg(
            Demanda_Total_kg=("Demanda (kg)", "sum"),
            Custo_Total_RS=("Custo Otimizado (R$)", "sum"),
            Economia_Gerada_RS=("Economia (R$)", "sum")
        )
        .sort_values(["Grupo Culinário", "Custo_Total_RS"], ascending=[True, False])
        .reset_index(drop=True)
    )
    st.dataframe(df_lista, use_container_width=True, hide_index=True)

    csv_download = df_lista.to_csv(sep=";", index=False, encoding="utf-8-sig").encode("utf-8-sig")
    st.download_button(
        label="⬇️ Baixar Lista de Compras Otimizada (.CSV)",
        data=csv_download,
        file_name=f"lista_compras_otimizada_{data_selecionada_str.replace('/', '-')}.csv",
        mime="text/csv"
    )

with tab3:
    st.subheader("Análise de Volatilidade Histórica por Ingrediente")
    col_f1, col_f2 = st.columns(2)

    grupos_unicos = sorted(df_c1["grupo_equivalencia"].unique())
    grupo_esc = col_f1.selectbox("Filtrar Grupo Culinário:", grupos_unicos, index=5)  # Padrão: Raízes e Tubérculos

    insumos_do_grupo = sorted(df_c1[df_c1["grupo_equivalencia"] == grupo_esc]["grupo_base"].unique())
    insumo_esc = col_f2.selectbox("Selecionar Ingrediente Genérico:", insumos_do_grupo)

    serie_insumo = df_c1[df_c1["grupo_base"] == insumo_esc].sort_values("data")
    media_val = serie_insumo["preco_efetivo_kg"].mean()
    limite_val = media_val + limiar_zscore * serie_insumo["preco_efetivo_kg"].std()

    fig_line = go.Figure()
    fig_line.add_trace(go.Scatter(
        x=serie_insumo["data"],
        y=serie_insumo["preco_efetivo_kg"],
        mode="lines+markers",
        name=f"Menor Preço Camada 1 ({insumo_esc})",
        line=dict(color="#1f78b4", width=2.5),
        text=serie_insumo["variedade_escolhida"],
        hovertemplate="<b>Data:</b> %{x|%d/%m/%Y}<br><b>Preço:</b> R$ %{y:.2f}/kg<br><b>Variedade:</b> %{text}<extra></extra>"
    ))
    fig_line.add_hline(
        y=limite_val,
        line_dash="dash",
        line_color="#d95f02",
        annotation_text=f"Gatilho de Alta (μ + {limiar_zscore}σ = R$ {limite_val:.2f}/kg)"
    )
    fig_line.update_layout(
        title=f"Evolução Histórica do Menor Preço por Quilo — {insumo_esc}",
        xaxis_title="Data do Pregão",
        yaxis_title="Preço Efetivo (R$/kg)",
        height=420
    )
    st.plotly_chart(fig_line, use_container_width=True)

    if not df_silver.empty:
        st.markdown(f"**Variedades comerciais de `{insumo_esc}` cotadas em {data_selecionada_str} (Camada Silver):**")
        df_vars_dia = df_silver[
            (df_silver["data"] == data_compra) &
            (df_silver["grupo_base"] == insumo_esc)
        ][["insumo", "preco_menor_kg", "preco_comum_kg", "preco_maior_kg"]].sort_values("preco_comum_kg")
        st.dataframe(df_vars_dia, use_container_width=True, hide_index=True)