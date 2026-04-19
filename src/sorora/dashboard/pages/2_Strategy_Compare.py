import streamlit as st
import plotly.graph_objects as go
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from sorora.core.config import list_scenario_files, scenario_name_from_path, load_mc_config
from sorora.analysis.mc_tools import compare_strategies_across_scenarios
from sorora.strategies.registry import get_strategies_for_round

st.title("Strategy Compare")

round_name = st.selectbox("Round", ["round1", "round2"], index=0)

scenarios_dir = ROOT / "configs" / "scenarios"
scenario_files = list_scenario_files(scenarios_dir)
base_cfg = load_mc_config(scenario_files[0])

strategy_names = list(get_strategies_for_round(base_cfg, round_name).keys())

if not strategy_names:
    st.warning(f"No strategies registered for {round_name}.")
    st.stop()

selected_strategies = st.multiselect(
    "Strategies",
    options=strategy_names,
    default=strategy_names[: min(4, len(strategy_names))],
)

selected_scenarios = st.multiselect(
    "Scenarios",
    options=[scenario_name_from_path(p) for p in scenario_files],
    default=[scenario_name_from_path(p) for p in scenario_files],
)

if not selected_strategies or not selected_scenarios:
    st.warning("Select at least one strategy and one scenario.")
    st.stop()

selected_paths = [p for p in scenario_files if scenario_name_from_path(p) in selected_scenarios]

with st.spinner("Comparing strategies across scenarios..."):
    df = compare_strategies_across_scenarios(round_name, selected_strategies, selected_paths)

st.subheader("Comparison Table")
st.dataframe(df, use_container_width=True)

metric_choice = st.selectbox(
    "Metric to plot",
    ["mean_final_pnl", "median_final_pnl", "p05_final_pnl", "std_final_pnl"]
)

fig = go.Figure()
for strategy in selected_strategies:
    sub = df[df["strategy"] == strategy]
    fig.add_trace(go.Bar(
        x=sub["scenario"],
        y=sub[metric_choice],
        name=strategy
    ))

fig.update_layout(
    barmode="group",
    title=f"{metric_choice} by strategy and scenario",
    xaxis_title="Scenario",
    yaxis_title=metric_choice,
    height=550
)

st.plotly_chart(fig, use_container_width=True)

csv = df.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download comparison.csv",
    data=csv,
    file_name=f"strategy_comparison_{round_name}.csv",
    mime="text/csv",
)

st.markdown("""
### Reading this page
- mean_final_pnl is expected value under the chosen scenario set.
- p05_final_pnl is the lower-tail robustness metric.
- std_final_pnl tells you how dispersed outcomes are.
- A strategy with slightly lower mean but better p05 may still be preferable.
""")