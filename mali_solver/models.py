from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

from mali_solver.state import StateKey


@dataclass(frozen=True)
class Move:
    src: int
    dst: int


@dataclass(frozen=True)
class SolveResult:
    solved: bool
    moves: Tuple[Move, ...]
    states_visited: int = 0
    dequeues: int = 0
    stop_reason: str = ""


ParentMap = Dict[StateKey, Tuple[StateKey, Move]]
