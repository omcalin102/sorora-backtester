from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from sorora.core.config import load_mc_config
from sorora.core.metrics import summarize_finals
from sorora.mc.engine import run_mc
from sorora.strategies.registry import get_strategies_for_round


def build_strategy_map(cfg, round_name: str):
    return get_strategies_for_round(cfg, round_name)


def run_named_strategy(cfg, round_name: str, strategy_name: str):
    strategy_map = build_strategy_map(cfg, round_name)
    aco_strategy, ipr_strategy = strategy_map[strategy_name]
    results = run_mc(cfg, aco_strategy=aco_strategy, ipr_strategy=ipr_strategy)
    summary = summarize_finals(results["finals"])
    return results, summary


def compare_strategies(cfg, round_name: str, strategy_names):
    rows = []
    for name in strategy_names:
        results, summary = run_named_strategy(cfg, round_name, name)
        row = {"strategy": name}
        row.update(summary)
        rows.append(row)
    return pd.DataFrame(rows)


def compare_strategies_across_scenarios(round_name: str, strategy_names, scenario_paths):
    rows = []
    for scenario_path in scenario_paths:
        cfg = load_mc_config(scenario_path)
        for strategy_name in strategy_names:
            _, summary = run_named_strategy(cfg, round_name, strategy_name)
            row = {
                "scenario": Path(scenario_path).stem,
                "strategy": strategy_name,
            }
            row.update(summary)
            rows.append(row)
    return pd.DataFrame(rows)