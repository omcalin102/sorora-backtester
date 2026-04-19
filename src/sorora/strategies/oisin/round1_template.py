from sorora.strategies.shared.round1_mc import (
    ACOFixedFairMaker,
    IPRPullbackAccumulator,
)


def get_oisin_round1_strategies(cfg):
    return {
        "oisin::pullback_base": (
            ACOFixedFairMaker(limit=cfg.aco_limit),
            IPRPullbackAccumulator(limit=cfg.ipr_limit),
        ),
    }