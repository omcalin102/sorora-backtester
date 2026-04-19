from sorora.strategies.shared.round1_mc import (
    ACOFixedFairMaker,
    IPRPullbackAccumulator,
)


def get_strategies(cfg):
    return {
        "Oisin :: PBA v1": (
            ACOFixedFairMaker(limit=cfg.aco_limit),
            IPRPullbackAccumulator(limit=cfg.ipr_limit),
        ),
    }