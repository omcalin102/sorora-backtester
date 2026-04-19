import pandas as pd


def summarize_finals(finals: pd.DataFrame) -> dict:
    return {
        "n_runs": int(len(finals)),
        "mean_final_pnl": float(finals["total_pnl"].mean()),
        "median_final_pnl": float(finals["total_pnl"].median()),
        "std_final_pnl": float(finals["total_pnl"].std()),
        "min_final_pnl": float(finals["total_pnl"].min()),
        "max_final_pnl": float(finals["total_pnl"].max()),
        "p05_final_pnl": float(finals["total_pnl"].quantile(0.05)),
        "p95_final_pnl": float(finals["total_pnl"].quantile(0.95)),
    }
