from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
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


def main():
    cfg_path = ROOT / "configs" / "shared" / "mc_base.yaml"
    cfg = load_mc_config(cfg_path)

    aco_strategy = ACOFixedFairMaker(limit=cfg.aco_limit)
    ipr_strategy = IPRPullbackAccumulator(limit=cfg.ipr_limit)
    # ipr_strategy = IPRMaxLong(limit=cfg.ipr_limit)

    results = run_mc(cfg, aco_strategy=aco_strategy, ipr_strategy=ipr_strategy)
    summary = summarize_finals(results["finals"])

    print("Sorora Lab Monte Carlo summary")
    for k, v in summary.items():
        if isinstance(v, float):
            print(f"{k}: {v:,.2f}")
        else:
            print(f"{k}: {v}")

    out_dir = ROOT / "reports" / "generated"
    out_dir.mkdir(parents=True, exist_ok=True)

    results["all_runs"].to_csv(out_dir / "all_runs.csv", index=False)
    results["avg_curve"].to_csv(out_dir / "avg_curve.csv", index=False)
    results["finals"].to_csv(out_dir / "finals.csv", index=False)

    with open(out_dir / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"Saved outputs to {out_dir}")


if __name__ == "__main__":
    main()