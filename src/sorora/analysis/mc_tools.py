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
from sorora.strategies.shared.round1_mc import (
    ACOFixedFairMaker,
    IPRMaxLong,
    IPRPullbackAccumulator,
)


def build_strategy_map(cfg):
    return {
        "IPR PullbackAccumulator": (
            ACOFixedFairMaker(limit=cfg.aco_limit),
            IPRPullbackAccumulator(limit=cfg.ipr_limit),
        ),
        "IPR MaxLong": (
            ACOFixedFairMaker(limit=cfg.aco_limit),
            IPRMaxLong(limit=cfg.ipr_limit),
        ),
    }


def run_named_strategy(cfg, strategy_name: str):
    strategy_map = build_strategy_map(cfg)
    aco_strategy, ipr_strategy = strategy_map[strategy_name]
    results = run_mc(cfg, aco_strategy=aco_strategy, ipr_strategy=ipr_strategy)
    summary = summarize_finals(results["finals"])
    return results, summary


def compare_strategies(cfg, strategy_names):
    rows = []
    for name in strategy_names:
        results, summary = run_named_strategy(cfg, name)
        row = {"strategy": name}
        row.update(summary)
        rows.append(row)
    return pd.DataFrame(rows)


def compare_strategies_across_scenarios(strategy_names, scenario_paths):
    rows = []
    for scenario_path in scenario_paths:
        cfg = load_mc_config(scenario_path)
        for strategy_name in strategy_names:
            _, summary = run_named_strategy(cfg, strategy_name)
            row = {
                "scenario": Path(scenario_path).stem,
                "strategy": strategy_name,
            }
            row.update(summary)
            rows.append(row)
    return pd.DataFrame(rows)
