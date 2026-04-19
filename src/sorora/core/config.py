from dataclasses import dataclass
from pathlib import Path
from typing import Union
import yaml


@dataclass
class MCConfig:
    n_runs: int
    n_steps: int
    seed: int

    aco_limit: int
    ipr_limit: int

    aco_base_price: float
    aco_kappa: float
    aco_noise_std: float
    aco_spread: float

    ipr_start_price: float
    ipr_drift_per_step: float
    ipr_noise_std: float
    ipr_pullback_prob: float
    ipr_pullback_mean: float
    ipr_pullback_std: float
    ipr_spread: float


def load_mc_config(path: Union[str, Path]) -> MCConfig:
    path = Path(path)
    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    return MCConfig(**raw)