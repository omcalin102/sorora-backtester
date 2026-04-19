import streamlit as st
import plotly.graph_objects as go
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from sorora.core.config import load_mc_config, list_scenario_files, scenario_name_from_path
from sorora.core.metrics import summarize_finals
from sorora.mc.engine import run_mc
from sorora.strategies.registry import get_strategies_for_round

st.title("MC Report")

round_name = st.selectbox("Round", ["round1", "round2"], index=0)

scenarios_dir = ROOT / "configs" / "scenarios"
scenario_files = list_scenario_files(scenarios_dir)
scenario_map = {scenario_name_from_path(p): p for p in scenario_files}

col0, col1, col2, col3 = st.columns(4)
with col0:
    scenario_name = st.selectbox("Scenario", list(scenario_map.keys()), index=0)
cfg = load_mc_config(scenario_map[scenario_name])

with col1:
    n_runs = st.number_input("Number of runs", min_value=10, max_value=1000, value=int(cfg.n_runs), step=10)
with col2:
    n_steps = st.number_input("Number of steps", min_value=100, max_value=5000, value=int(cfg.n_steps), step=100)

cfg.n_runs = int(n_runs)
cfg.n_steps = int(n_steps)

strategy_map = get_strategies_for_round(cfg, round_name)
if not strategy_map:
    st.warning(f"No registered strategies found for {round_name}.")
    st.stop()

with col3:
    strategy_name = st.selectbox("Strategy", list(strategy_map.keys()), index=0)

aco_strategy, ipr_strategy = strategy_map[strategy_name]

with st.spinner("Running Monte Carlo..."):
    results = run_mc(cfg, aco_strategy=aco_strategy, ipr_strategy=ipr_strategy)

all_runs = results["all_runs"]
avg = results["avg_curve"]
finals = results["finals"]
summary = summarize_finals(finals)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Mean Final PnL", f"{summary['mean_final_pnl']:,.0f}")
m2.metric("Median Final PnL", f"{summary['median_final_pnl']:,.0f}")
m3.metric("P05 Final PnL", f"{summary['p05_final_pnl']:,.0f}")
m4.metric("Std Dev", f"{summary['std_final_pnl']:,.0f}")

show_all = st.checkbox("Show all runs", value=True)

fig = go.Figure()

if show_all:
    for run_id, df in all_runs.groupby("run_id"):
        fig.add_trace(go.Scatter(
            x=df["t"],
            y=df["total_pnl"],
            mode="lines",
            line=dict(width=1),
            opacity=0.15,
            name=f"Run {run_id}",
            showlegend=False
        ))

fig.add_trace(go.Scatter(
    x=avg["t"],
    y=avg["total_pnl"],
    mode="lines",
    line=dict(width=3),
    name="Average Total"
))
fig.add_trace(go.Scatter(
    x=avg["t"],
    y=avg["aco_pnl"],
    mode="lines",
    line=dict(width=2, dash="dash"),
    name="ACO Average"
))
fig.add_trace(go.Scatter(
    x=avg["t"],
    y=avg["ipr_pnl"],
    mode="lines",
    line=dict(width=2, dash="dot"),
    name="IPR Average"
))

fig.update_layout(
    title=f"Equity Curves - {round_name} - {scenario_name} - {strategy_name}",
    xaxis_title="Step",
    yaxis_title="PnL",
    height=600
)

st.plotly_chart(fig, use_container_width=True)

hist = go.Figure()
hist.add_trace(go.Histogram(x=finals["total_pnl"], nbinsx=30, name="Final PnL"))
hist.update_layout(
    title="Final PnL Distribution",
    xaxis_title="Final PnL",
    yaxis_title="Count",
    height=450
)
st.plotly_chart(hist, use_container_width=True)

st.subheader("Scenario Config")
st.json(cfg.__dict__)

st.subheader("Summary")
st.json(summary)

csv = finals.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download finals.csv",
    data=csv,
    file_name=f"finals_{round_name}_{scenario_name}_{strategy_name.replace('::','_')}.csv",
    mime="text/csv",
)