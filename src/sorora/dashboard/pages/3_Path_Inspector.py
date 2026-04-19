import streamlit as st
import plotly.graph_objects as go
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from sorora.core.config import load_mc_config
from sorora.analysis.mc_tools import run_named_strategy

st.title("Path Inspector")

cfg_path = ROOT / "configs" / "shared" / "mc_base.yaml"
cfg = load_mc_config(cfg_path)

col1, col2, col3 = st.columns(3)
with col1:
    n_runs = st.number_input("Number of runs", min_value=10, max_value=500, value=int(cfg.n_runs), step=10, key="path_runs")
with col2:
    n_steps = st.number_input("Number of steps", min_value=100, max_value=5000, value=int(cfg.n_steps), step=100, key="path_steps")
with col3:
    strategy_name = st.selectbox("Strategy", ["IPR PullbackAccumulator", "IPR MaxLong"])

cfg.n_runs = int(n_runs)
cfg.n_steps = int(n_steps)

with st.spinner("Generating paths..."):
    results, summary = run_named_strategy(cfg, strategy_name)

all_runs = results["all_runs"]
run_ids = sorted(all_runs["run_id"].unique().tolist())

selected_run = st.selectbox("Run ID", run_ids, index=0)

run_df = all_runs[all_runs["run_id"] == selected_run].copy()

fig = go.Figure()
fig.add_trace(go.Scatter(
    x=run_df["t"],
    y=run_df["total_pnl"],
    mode="lines",
    name="Total PnL",
    line=dict(width=3)
))
fig.add_trace(go.Scatter(
    x=run_df["t"],
    y=run_df["aco_pnl"],
    mode="lines",
    name="ACO PnL",
    line=dict(width=2, dash="dash")
))
fig.add_trace(go.Scatter(
    x=run_df["t"],
    y=run_df["ipr_pnl"],
    mode="lines",
    name="IPR PnL",
    line=dict(width=2, dash="dot")
))

fig.update_layout(
    title=f"Run {selected_run} PnL Path",
    xaxis_title="Step",
    yaxis_title="PnL",
    height=600
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Selected Run Summary")
final_row = run_df.iloc[-1]
c1, c2, c3 = st.columns(3)
c1.metric("Final Total PnL", f"{final_row['total_pnl']:,.0f}")
c2.metric("Final ACO PnL", f"{final_row['aco_pnl']:,.0f}")
c3.metric("Final IPR PnL", f"{final_row['ipr_pnl']:,.0f}")

st.subheader("Run Data")
st.dataframe(run_df.tail(25), use_container_width=True)

st.info("This page is for inspecting one sampled Monte Carlo run in detail.")
