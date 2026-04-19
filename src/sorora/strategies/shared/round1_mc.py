from dataclasses import dataclass
from typing import Dict

from sorora.mc.engine import StepState, StepResult


def execute_buy(position: int, cash: float, qty: int, price: float, limit: int):
    qty = max(0, min(qty, limit - position))
    if qty <= 0:
        return position, cash, 0
    return position + qty, cash - qty * price, qty


def execute_sell(position: int, cash: float, qty: int, price: float, limit: int):
    qty = max(0, min(qty, limit + position))
    if qty <= 0:
        return position, cash, 0
    return position - qty, cash + qty * price, qty


@dataclass
class ACOFixedFairMaker:
    true_price: float = 10000.0
    take_size: int = 4
    passive_size: int = 3
    limit: int = 80

    def on_step(self, state: StepState) -> StepResult:
        pos, cash = state.position, state.cash
        book = state.book
        debug: Dict = {}

        if book.best_ask < self.true_price:
            pos, cash, bought = execute_buy(pos, cash, min(book.ask_size, self.take_size), book.best_ask, self.limit)
            debug["aggr_buy"] = bought

        if book.best_bid > self.true_price:
            pos, cash, sold = execute_sell(pos, cash, min(book.bid_size, self.take_size), book.best_bid, self.limit)
            debug["aggr_sell"] = sold

        if book.best_bid + 1 < self.true_price and pos < self.limit and (state.t % 14 == 0):
            pos, cash, pb = execute_buy(pos, cash, self.passive_size, book.best_bid + 1, self.limit)
            debug["passive_bid_fill"] = pb

        if book.best_ask - 1 > self.true_price and pos > -self.limit and (state.t % 17 == 0):
            pos, cash, ps = execute_sell(pos, cash, self.passive_size, book.best_ask - 1, self.limit)
            debug["passive_ask_fill"] = ps

        return StepResult(pos, cash, state.trader_data.copy(), debug)


@dataclass
class IPRMaxLong:
    target_pos: int = 80
    limit: int = 80

    def on_step(self, state: StepState) -> StepResult:
        pos, cash = state.position, state.cash
        book = state.book
        need = self.target_pos - pos
        debug: Dict = {"target": self.target_pos}

        if need > 0:
            qty = min(need, max(book.ask_size, 8))
            pos, cash, bought = execute_buy(pos, cash, qty, book.best_ask, self.limit)
            debug["bought"] = bought

            remaining = self.target_pos - pos
            if remaining > 0 and (state.t % 5 == 0):
                pos, cash, bought2 = execute_buy(pos, cash, min(remaining, 2), max(book.best_bid + 1, book.best_ask - 1), self.limit)
                debug["passive_topup"] = bought2

        return StepResult(pos, cash, state.trader_data.copy(), debug)


@dataclass
class IPRPullbackAccumulator:
    fast_alpha: float = 0.20
    slow_alpha: float = 0.04
    base_target: int = 45
    normal_target: int = 60
    max_target: int = 80
    dip_threshold: float = 3.5
    ext_threshold: float = 10.0
    pressure_buy: float = 0.12
    limit: int = 80

    def on_step(self, state: StepState) -> StepResult:
        pos, cash = state.position, state.cash
        book = state.book
        td = state.trader_data.copy()

        mid = book.mid
        prev_fast = td.get("fast_ema", mid)
        prev_slow = td.get("slow_ema", mid)

        fast = self.fast_alpha * mid + (1 - self.fast_alpha) * prev_fast
        slow = self.slow_alpha * mid + (1 - self.slow_alpha) * prev_slow

        td["fast_ema"] = fast
        td["slow_ema"] = slow

        trend = fast - slow
        dip = fast - mid
        pressure = book.pressure

        target = self.base_target
        if trend > 0:
            target = self.normal_target
        if trend > 0 and (dip >= self.dip_threshold or pressure > self.pressure_buy):
            target = self.max_target

        debug = {
            "mid": round(mid, 2),
            "fast": round(fast, 2),
            "slow": round(slow, 2),
            "trend": round(trend, 2),
            "dip": round(dip, 2),
            "pressure": round(pressure, 2),
            "target": target,
        }

        need = target - pos
        if need > 0:
            qty = min(need, max(book.ask_size, 6))
            pos, cash, bought = execute_buy(pos, cash, qty, book.best_ask, self.limit)
            debug["bought"] = bought

            if target - pos > 0 and (state.t % 6 == 0):
                pos, cash, passive = execute_buy(pos, cash, min(target - pos, 2), max(book.best_bid + 1, book.best_ask - 1), self.limit)
                debug["passive_topup"] = passive

        extra = pos - self.base_target
        if extra > 0 and trend < 0 and (mid - fast) >= self.ext_threshold and (state.t % 11 == 0):
            pos, cash, sold = execute_sell(pos, cash, min(extra // 2 + 1, max(book.bid_size, 3)), book.best_bid, self.limit)
            debug["trimmed"] = sold

        return StepResult(pos, cash, td, debug)
