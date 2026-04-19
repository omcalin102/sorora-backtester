import streamlit as st
import plotly.graph_objects as go
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from sorora.core.config import load_mc_config
from sorora.analysis.mc_tools import compare_strategies, run_named_strategy

st.title("Strategy Compare")

cfg_path = ROOT / "configs" / "shared" / "mc_base.yaml"
cfg = load_mc_config(cfg_path)

col1, col2 = st.columns(2)
with col1:
    n_runs = st.number_input("Number of runs", min_value=10, max_value=1000, value=int(cfg.n_runs), step=10, key="cmp_runs")
with col2:
    n_steps = st.number_input("Number of steps", min_value=100, max_value=5000, value=int(cfg.n_steps), step=100, key="cmp_steps")

cfg.n_runs = int(n_runs)
cfg.n_steps = int(n_steps)

strategy_names = [
    "IPR PullbackAccumulator",
    "IPR MaxLong",
]

selected = st.multiselect(
    "Strategies to compare",
    options=strategy_names,
    default=strategy_names,
)

if not selected:
    st.warning("Select at least one strategy.")
    st.stop()

with st.spinner("Running strategy comparison..."):
    df = compare_strategies(cfg, selected)

st.subheader("Summary Table")
st.dataframe(df, use_container_width=True)

metric_cols = st.columns(min(4, len(selected)))
for i, (_, row) in enumerate(df.iterrows()):
    with metric_cols[i % len(metric_cols)]:
        st.metric(
            row["strategy"],
            f"{row['mean_final_pnl']:,.0f}",
            delta=f"P05 {row['p05_final_pnl']:,.0f}"
        )

st.subheader("Average Equity Curves")
fig = go.Figure()

for name in selected:
    results, summary = run_named_strategy(cfg, name)
    avg = results["avg_curve"]

    fig.add_trace(go.Scatter(
        x=avg["t"],
        y=avg["total_pnl"],
        mode="lines",
        name=name,
        line=dict(width=3)
    ))

fig.update_layout(
    title="Average Total PnL by Strategy",
    xaxis_title="Step",
    yaxis_title="PnL",
    height=600
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Comparison Notes")
st.markdown("""
- **Mean Final PnL** gives expected performance under the current scenario assumptions.
- **P05 Final PnL** is a rough bad-case metric.
- **Std Dev** tells you how stable or unstable the strategy is.
- Use this page to compare strategy families, not to predict exact IMC leaderboard scores.
""")
