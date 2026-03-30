from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from src.pipeline import BRIEFING_PATH, run_pipeline
from src.sample_data import load_competitors, load_market_signals


st.set_page_config(
    page_title="Market Intelligence CrewAI",
    page_icon="📈",
    layout="wide",
)

st.title("Market Intelligence CrewAI")
st.caption(
    "MVP multiagente para transformar sinais de mercado em um briefing executivo com apoio de agentes especializados."
)

with st.sidebar:
    st.subheader("Configuração do briefing")
    sector = st.selectbox("Setor", ["AI Operations", "Fintech Infrastructure", "Climate SaaS"])
    segment = st.selectbox("Segmento", ["Mid-market SaaS", "Enterprise", "SMB"])
    business_goal = st.text_area(
        "Objetivo de negócio",
        value="Assess whether this market is attractive for a focused entry strategy.",
        height=120,
    )
    should_run = st.button("Gerar briefing")


if should_run or not BRIEFING_PATH.exists():
    briefing = run_pipeline(sector=sector, segment=segment, business_goal=business_goal)
else:
    briefing = json.loads(Path(BRIEFING_PATH).read_text(encoding="utf-8"))

filtered_signals = load_market_signals()
filtered_signals = filtered_signals[
    (filtered_signals["sector"] == briefing["sector"])
    & (filtered_signals["segment"] == briefing["segment"])
]
if filtered_signals.empty:
    filtered_signals = load_market_signals()

filtered_competitors = load_competitors()
filtered_competitors = filtered_competitors[
    (filtered_competitors["sector"] == briefing["sector"])
    & (filtered_competitors["segment"] == briefing["segment"])
]
if filtered_competitors.empty:
    filtered_competitors = load_competitors()

top_metrics = st.columns(4)
top_metrics[0].metric("Modo de execução", briefing["runtime_mode"])
top_metrics[1].metric("Agentes definidos", briefing["agent_count"])
top_metrics[2].metric("Sinais avaliados", briefing["signals_evaluated"])
top_metrics[3].metric("Score de oportunidade", briefing["opportunity_score"])

st.markdown("### Arquitetura multiagente")
st.markdown(
    """
    - `Research Agent`: sintetiza sinais de demanda e adoção.
    - `Competitor Agent`: consolida posicionamento competitivo e whitespace.
    - `Trend Agent`: destaca padrões de mercado e vetores de crescimento.
    - `Risk Agent`: aponta riscos de adoção, compliance e execução.
    - `Executive Summary Agent`: transforma os insumos em recomendação executiva.
    """
)

col1, col2 = st.columns([1.4, 1.0])

with col1:
    st.subheader("Resumo executivo")
    executive = briefing["executive_summary_agent_output"]
    st.success(executive["recommendation"])
    st.write(executive["summary"])
    st.markdown("**Próximos passos sugeridos**")
    for step in executive["next_steps"]:
      st.write(f"- {step}")

    st.subheader("Saída dos agentes")
    tabs = st.tabs(
        [
            "Research Agent",
            "Competitor Agent",
            "Trend Agent",
            "Risk Agent",
        ]
    )

    with tabs[0]:
        st.json(briefing["research_agent_output"])
    with tabs[1]:
        st.json(briefing["competitor_agent_output"])
    with tabs[2]:
        st.json(briefing["trend_agent_output"])
    with tabs[3]:
        st.json(briefing["risk_agent_output"])

with col2:
    st.subheader("Base usada no MVP")
    st.write("Sinais de mercado")
    st.dataframe(filtered_signals, use_container_width=True, height=260)
    st.write("Concorrentes")
    st.dataframe(filtered_competitors, use_container_width=True, height=220)

st.subheader("Artefato persistido")
st.code(Path(BRIEFING_PATH).read_text(encoding="utf-8"), language="json")
