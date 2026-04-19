import streamlit as st
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from sorora.core.config import load_mc_config, list_scenario_files
from sorora.strategies.registry import get_all_round1_strategies

st.title("Team Strategies")

scenario_files = list_scenario_files(ROOT / "configs" / "scenarios")
cfg = load_mc_config(scenario_files[0])

strategy_map = get_all_round1_strategies(cfg)

grouped = {}
for name in strategy_map.keys():
    owner = name.split("::")[0]
    grouped.setdefault(owner, []).append(name)

for owner, names in grouped.items():
    st.subheader(owner.capitalize())
    for n in names:
        st.write(f"- {n}")