from sorora.strategies.shared.round1_mc import (
    ACOFixedFairMaker,
    IPRMaxLong,
)


def get_kyan_round1_strategies(cfg):
    return {
        "kyan::maxlong_base": (
            ACOFixedFairMaker(limit=cfg.aco_limit),
            IPRMaxLong(limit=cfg.ipr_limit),
        ),
    }