"""
Oliver Round 2 initial strategy slot.

Expected concept:
- ACO uses more dynamic / wall-mid-aware fair logic
- IPR stays strongly long-biased

Replace the internals here with the exact round 2 code body if needed.
"""

from sorora.strategies.shared.round1_mc import (
    ACOFixedFairMaker,
    IPRMaxLong,
)


def get_strategies(cfg):
    return {
        "Oliver :: WMM_MXL v1": (
            ACOFixedFairMaker(limit=cfg.aco_limit),
            IPRMaxLong(limit=cfg.ipr_limit),
        ),
    }