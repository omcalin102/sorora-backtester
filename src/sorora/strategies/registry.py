from sorora.strategies.shared.round1_mc import (
    ACOFixedFairMaker,
    IPRMaxLong,
    IPRPullbackAccumulator,
)

# Team modules
from sorora.strategies.oisin.round1_template import get_oisin_round1_strategies
from sorora.strategies.kyan.round1_template import get_kyan_round1_strategies
from sorora.strategies.oliver.round1_template import get_oliver_round1_strategies
from sorora.strategies.chris.round1_template import get_chris_round1_strategies
from sorora.strategies.extra.round1_template import get_extra_round1_strategies


def get_shared_round1_strategies(cfg):
    return {
        "shared::IPR PullbackAccumulator": (
            ACOFixedFairMaker(limit=cfg.aco_limit),
            IPRPullbackAccumulator(limit=cfg.ipr_limit),
        ),
        "shared::IPR MaxLong": (
            ACOFixedFairMaker(limit=cfg.aco_limit),
            IPRMaxLong(limit=cfg.ipr_limit),
        ),
    }


def get_all_round1_strategies(cfg):
    strategies = {}
    strategies.update(get_shared_round1_strategies(cfg))
    strategies.update(get_oisin_round1_strategies(cfg))
    strategies.update(get_kyan_round1_strategies(cfg))
    strategies.update(get_oliver_round1_strategies(cfg))
    strategies.update(get_chris_round1_strategies(cfg))
    strategies.update(get_extra_round1_strategies(cfg))
    return strategies