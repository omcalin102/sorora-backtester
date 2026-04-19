from sorora.strategies.shared.round1_mc import (
    ACOFixedFairMaker,
    IPRMaxLong,
)


def get_strategies(cfg):
    return {
        "Oliver :: MXL v1": (
            ACOFixedFairMaker(limit=cfg.aco_limit),
            IPRMaxLong(limit=cfg.ipr_limit),
        ),
    }