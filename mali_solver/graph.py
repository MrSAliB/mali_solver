from __future__ import annotations

from typing import Iterator, List, Optional, Sequence, Tuple

from mali_solver.bottle import Bottle
from mali_solver.models import Move, ParentMap
from mali_solver.state import StateKey, bottles_from_state_key, state_key_from_bottles


def try_pour(
    bottles: Tuple[Bottle, ...], src: int, dst: int
) -> Optional[Tuple[Bottle, ...]]:
    if src == dst:
        return None
    poured = bottles[src].pour_to(bottles[dst])
    if poured is None:
        return None
    a, b = poured
    nxt = list(bottles)
    nxt[src] = a
    nxt[dst] = b
    return tuple(nxt)


def iter_successors(state_key: StateKey) -> Iterator[Tuple[StateKey, Move]]:
    bottles = bottles_from_state_key(state_key)
    n = len(bottles)
    for src in range(n):
        for dst in range(n):
            nxt = try_pour(bottles, src, dst)
            if nxt is None:
                continue
            yield state_key_from_bottles(nxt), Move(src, dst)


def reconstruct_path(
    start: StateKey, goal: StateKey, parent: ParentMap
) -> Tuple[Move, ...]:
    path: List[Move] = []
    cur = goal
    while cur != start:
        prev, move = parent[cur]
        path.append(move)
        cur = prev
    path.reverse()
    return tuple(path)
