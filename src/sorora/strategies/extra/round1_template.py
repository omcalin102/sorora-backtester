from sorora.strategies.shared.round1_mc import (
    ACOFixedFairMaker,
    IPRPullbackAccumulator,
)


def get_extra_round1_strategies(cfg):
    return {
        "extra::sandbox": (
            ACOFixedFairMaker(limit=cfg.aco_limit),
            IPRPullbackAccumulator(limit=cfg.ipr_limit),
        ),
    }