from __future__ import annotations

from typing import Sequence, Tuple

from mali_solver.bottle import Bottle

StateKey = Tuple[Tuple[int, Tuple[str, ...]], ...]


def state_key_from_bottles(bottles: Sequence[Bottle]) -> StateKey:
    return tuple((b.capacity, b.colors) for b in bottles)


def bottles_from_state_key(key: StateKey) -> Tuple[Bottle, ...]:
    return tuple(Bottle(capacity=cap, colors=cols) for cap, cols in key)


def is_solved(bottles: Sequence[Bottle]) -> bool:
    return all(b.is_solved_bottle() for b in bottles)
