import streamlit as st
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from sorora.core.config import load_mc_config, list_scenario_files
from sorora.strategies.registry import get_round1_strategies, get_round2_strategies

st.title("Team Strategies")

scenario_files = list_scenario_files(ROOT / "configs" / "scenarios")
cfg = load_mc_config(scenario_files[0])

round1 = get_round1_strategies(cfg)
round2 = get_round2_strategies(cfg)

st.subheader("Round 1")
if round1:
    for name in round1.keys():
        st.write(f"- {name}")
else:
    st.write("No registered Round 1 strategies.")

st.subheader("Round 2")
if round2:
    for name in round2.keys():
        st.write(f"- {name}")
else:
    st.write("No registered Round 2 strategies.")