from sorora.strategies.round1.oisin.Oisin_PBA_v1 import get_strategies as get_oisin_r1_pba_v1
from sorora.strategies.round1.oliver.Oliver_MXL_v1 import get_strategies as get_oliver_r1_mxl_v1

from sorora.strategies.round2.oisin.Oisin_R2_slot import get_strategies as get_oisin_r2_slot
from sorora.strategies.round2.oliver.Oliver_WMM_MXL_v1 import get_strategies as get_oliver_r2_wmm_mxl_v1


def get_round1_strategies(cfg):
    strategies = {}
    strategies.update(get_oisin_r1_pba_v1(cfg))
    strategies.update(get_oliver_r1_mxl_v1(cfg))
    return strategies


def get_round2_strategies(cfg):
    strategies = {}
    strategies.update(get_oisin_r2_slot(cfg))
    strategies.update(get_oliver_r2_wmm_mxl_v1(cfg))
    return strategies


def get_strategies_for_round(cfg, round_name: str):
    if round_name == "round1":
        return get_round1_strategies(cfg)
    if round_name == "round2":
        return get_round2_strategies(cfg)
    return {}