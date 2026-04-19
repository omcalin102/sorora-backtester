from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Protocol
import numpy as np
import pandas as pd

from sorora.core.config import MCConfig


@dataclass
class SyntheticBook:
    best_bid: float
    best_ask: float
    bid_size: int
    ask_size: int
    bid_wall: float
    ask_wall: float
    bid_wall_size: int
    ask_wall_size: int

    @property
    def mid(self) -> float:
        return (self.best_bid + self.best_ask) / 2.0

    @property
    def wall_mid(self) -> float:
        return (self.bid_wall + self.ask_wall) / 2.0

    @property
    def pressure(self) -> float:
        return (self.bid_size - self.ask_size) / max(1, self.bid_size + self.ask_size)


@dataclass
class StepState:
    t: int
    product: str
    book: SyntheticBook
    position: int
    cash: float
    trader_data: Dict


@dataclass
class StepResult:
    new_position: int
    new_cash: float
    trader_data: Dict
    debug: Dict


class Strategy(Protocol):
    def on_step(self, state: StepState) -> StepResult:
        ...


def generate_aco_path(cfg: MCConfig, rng: np.random.Generator) -> np.ndarray:
    prices = np.empty(cfg.n_steps)
    prices[0] = cfg.aco_base_price + 1.5
    for t in range(1, cfg.n_steps):
        prev = prices[t - 1]
        mr = cfg.aco_kappa * (cfg.aco_base_price - prev)
        shock = rng.normal(0, cfg.aco_noise_std)
        prices[t] = prev + mr + shock
    return prices


def generate_ipr_path(cfg: MCConfig, rng: np.random.Generator) -> np.ndarray:
    prices = np.empty(cfg.n_steps)
    prices[0] = cfg.ipr_start_price - 1.5
    for t in range(1, cfg.n_steps):
        drift = cfg.ipr_drift_per_step
        shock = rng.normal(0, cfg.ipr_noise_std)
        pullback = 0.0
        if rng.random() < cfg.ipr_pullback_prob:
            pullback = rng.normal(cfg.ipr_pullback_mean, cfg.ipr_pullback_std)
        prices[t] = prices[t - 1] + drift + shock + pullback
    return prices


def build_book(product: str, mid: float, spread: float, rng: np.random.Generator) -> SyntheticBook:
    half = spread / 2.0
    best_bid = np.floor(mid - half)
    best_ask = np.ceil(mid + half)

    if product == "ASH_COATED_OSMIUM":
        top_mean, top_jitter = 14, 5
        wall_mean, wall_jitter = 26, 8
    else:
        top_mean, top_jitter = 12, 4
        wall_mean, wall_jitter = 20, 7

    bid_size = max(1, int(round(top_mean + rng.integers(-top_jitter, top_jitter + 1))))
    ask_size = max(1, int(round(top_mean + rng.integers(-top_jitter, top_jitter + 1))))

    bid_wall = best_bid - rng.integers(0, 3)
    ask_wall = best_ask + rng.integers(0, 3)
    bid_wall_size = max(bid_size, int(round(wall_mean + rng.integers(-wall_jitter, wall_jitter + 1))))
    ask_wall_size = max(ask_size, int(round(wall_mean + rng.integers(-wall_jitter, wall_jitter + 1))))

    return SyntheticBook(
        best_bid=float(best_bid),
        best_ask=float(best_ask),
        bid_size=bid_size,
        ask_size=ask_size,
        bid_wall=float(bid_wall),
        ask_wall=float(ask_wall),
        bid_wall_size=bid_wall_size,
        ask_wall_size=ask_wall_size,
    )


def mark_to_market(cash: float, position: int, mid: float) -> float:
    return cash + position * mid


def run_product_path(
    product: str,
    mids: np.ndarray,
    spread: float,
    strategy: Strategy,
    limit: int,
    cfg: MCConfig,
    rng: np.random.Generator,
) -> pd.DataFrame:
    position = 0
    cash = 0.0
    trader_data: Dict = {}
    rows: List[Dict] = []

    for t, mid in enumerate(mids):
        book = build_book(product, float(mid), spread, rng)
        state = StepState(
            t=t,
            product=product,
            book=book,
            position=position,
            cash=cash,
            trader_data=trader_data.copy(),
        )
        result = strategy.on_step(state)

        position = int(np.clip(result.new_position, -limit, limit))
        cash = float(result.new_cash)
        trader_data = result.trader_data.copy()

        pnl = mark_to_market(cash, position, book.mid)
        row = {
            "t": t,
            "product": product,
            "mid": book.mid,
            "best_bid": book.best_bid,
            "best_ask": book.best_ask,
            "wall_mid": book.wall_mid,
            "pressure": book.pressure,
            "position": position,
            "cash": cash,
            "pnl": pnl,
        }
        row.update({f"debug_{k}": v for k, v in result.debug.items()})
        rows.append(row)

    return pd.DataFrame(rows)


def run_mc(cfg: MCConfig, aco_strategy: Strategy, ipr_strategy: Strategy) -> Dict[str, pd.DataFrame]:
    master_rows = []
    rng = np.random.default_rng(cfg.seed)

    for run_id in range(cfg.n_runs):
        local_rng = np.random.default_rng(rng.integers(0, 10_000_000))

        aco_path = generate_aco_path(cfg, local_rng)
        ipr_path = generate_ipr_path(cfg, local_rng)

        aco_df = run_product_path(
            "ASH_COATED_OSMIUM",
            aco_path,
            cfg.aco_spread,
            aco_strategy,
            cfg.aco_limit,
            cfg,
            local_rng,
        )
        ipr_df = run_product_path(
            "INTARIAN_PEPPER_ROOT",
            ipr_path,
            cfg.ipr_spread,
            ipr_strategy,
            cfg.ipr_limit,
            cfg,
            local_rng,
        )

        summary = pd.DataFrame({
            "run_id": run_id,
            "t": aco_df["t"].values,
            "aco_pnl": aco_df["pnl"].values,
            "ipr_pnl": ipr_df["pnl"].values,
        })
        summary["total_pnl"] = summary["aco_pnl"] + summary["ipr_pnl"]
        master_rows.append(summary)

    all_runs = pd.concat(master_rows, ignore_index=True)
    avg = all_runs.groupby("t", as_index=False)[["total_pnl", "aco_pnl", "ipr_pnl"]].mean()
    finals = all_runs.groupby("run_id", as_index=False).tail(1).reset_index(drop=True)

    return {
        "all_runs": all_runs,
        "avg_curve": avg,
        "finals": finals,
    }
