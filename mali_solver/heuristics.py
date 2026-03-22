from __future__ import annotations

from typing import Dict, Set

from mali_solver.state import StateKey, bottles_from_state_key


def _color_to_bottle_indices(state_key: StateKey) -> Dict[str, Set[int]]:
    bottles = bottles_from_state_key(state_key)
    color_to_bottles: Dict[str, Set[int]] = {}
    for i, b in enumerate(bottles):
        for c in set(b.colors):
            color_to_bottles.setdefault(c, set()).add(i)
    return color_to_bottles


def heuristic_max_bottles_per_color(state_key: StateKey) -> int:
    """
    max over colors of (k-1), where k = number of bottles containing that color.
    Often small on messy boards, so A* behaves similarly to BFS.
    """
    h = 0
    for idxs in _color_to_bottle_indices(state_key).values():
        if len(idxs) > 1:
            h = max(h, len(idxs) - 1)
    return h


def heuristic_sum_bottles_per_color(state_key: StateKey) -> int:
    """
    Sum over colors of (k-1) for k>1. Stronger guidance than ``max`` for large levels.
    May not be admissible for optimal path length; use ``weight`` in A* accordingly.
    """
    total = 0
    for idxs in _color_to_bottle_indices(state_key).values():
        if len(idxs) > 1:
            total += len(idxs) - 1
    return total
