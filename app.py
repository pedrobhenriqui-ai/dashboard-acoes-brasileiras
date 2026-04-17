import streamlit as st
import yfinance as yf
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

TICKERS = {
    "Petrobras (PETR4)": "PETR4.SA",
    "Bradesco (BBDC4)": "BBDC4.SA",
    "Ambev (ABEV3)": "ABEV3.SA",
}
START = "2025-01-01"
END = "2025-12-31"
CORES = {
    "Petrobras (PETR4)": "#009b77",
    "Bradesco (BBDC4)": "#cc0000",
    "Ambev (ABEV3)": "#f5a623",
}

st.set_page_config(page_title="Ações Brasileiras 2025", layout="wide")
st.title("Dashboard de Ações Brasileiras — 2025")
st.caption("Cotação e performance de PETR4 · BBDC4 · ABEV3 ao longo de 2025")


@st.cache_data(show_spinner="Carregando dados da B3...")
def carregar_dados():
    frames = {}
    for nome, ticker in TICKERS.items():
        df = yf.download(ticker, start=START, end=END, auto_adjust=True, progress=False)
        if not df.empty:
            df = df[["Close", "Volume"]].copy()
            df.columns = ["Fechamento", "Volume"]
            df.index = pd.to_datetime(df.index)
            frames[nome] = df
    return frames


dados = carregar_dados()

if not dados:
    st.error("Não foi possível carregar os dados. Verifique sua conexão.")
    st.stop()

# --- Cards de resumo ---
st.subheader("Resumo do Ano")
cols = st.columns(len(dados))
for col, (nome, df) in zip(cols, dados.items()):
    preco_inicial = float(df["Fechamento"].iloc[0])
    preco_final = float(df["Fechamento"].iloc[-1])
    variacao = (preco_final - preco_inicial) / preco_inicial * 100
    maximo = float(df["Fechamento"].max())
    minimo = float(df["Fechamento"].min())
    with col:
        st.markdown(f"**{nome}**")
        st.metric(
            label=f"Fechamento final",
            value=f"R$ {preco_final:.2f}",
            delta=f"{variacao:+.2f}%",
        )
        st.caption(f"Máx: R$ {maximo:.2f} · Mín: R$ {minimo:.2f}")

st.divider()

# --- Abas dos gráficos ---
aba1, aba2, aba3 = st.tabs(["Cotação", "Performance (%)", "Volume"])

with aba1:
    st.subheader("Cotação de Fechamento (R$)")
    fig = go.Figure()
    for nome, df in dados.items():
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df["Fechamento"],
            name=nome,
            line=dict(color=CORES[nome], width=2),
        ))
    fig.update_layout(
        xaxis_title="Data",
        yaxis_title="Preço (R$)",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        height=450,
    )
    st.plotly_chart(fig, use_container_width=True)

with aba2:
    st.subheader("Performance Comparativa (base 0% em Jan/2025)")
    fig2 = go.Figure()
    for nome, df in dados.items():
        base = float(df["Fechamento"].iloc[0])
        perf = (df["Fechamento"] / base - 1) * 100
        fig2.add_trace(go.Scatter(
            x=df.index,
            y=perf,
            name=nome,
            line=dict(color=CORES[nome], width=2),
        ))
    fig2.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    fig2.update_layout(
        xaxis_title="Data",
        yaxis_title="Variação (%)",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        height=450,
    )
    st.plotly_chart(fig2, use_container_width=True)

with aba3:
    st.subheader("Volume Médio Mensal")
    acao_sel = st.selectbox("Selecione a ação:", list(dados.keys()))
    df_vol = dados[acao_sel].copy()
    df_vol["Mes"] = df_vol.index.to_period("M").astype(str)
    vol_mensal = df_vol.groupby("Mes")["Volume"].mean().reset_index()
    vol_mensal.columns = ["Mês", "Volume Médio"]
    fig3 = px.bar(
        vol_mensal,
        x="Mês",
        y="Volume Médio",
        color_discrete_sequence=[CORES[acao_sel]],
        labels={"Volume Médio": "Volume Médio Diário"},
    )
    fig3.update_layout(height=420, xaxis_tickangle=-30)
    st.plotly_chart(fig3, use_container_width=True)

st.caption("Fonte: Yahoo Finance via yfinance · Dados em BRL")

