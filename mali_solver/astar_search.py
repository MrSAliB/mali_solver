from __future__ import annotations

import heapq
import math
from typing import Callable, List, NamedTuple, Optional, Sequence, Tuple

from mali_solver.bottle import Bottle
from mali_solver.debug_print import debug_print_state, debug_print_successors_sample
from mali_solver.graph import iter_successors, reconstruct_path
from mali_solver.heuristics import heuristic_max_bottles_per_color, heuristic_sum_bottles_per_color
from mali_solver.models import Move, ParentMap, SolveResult
from mali_solver.state import StateKey, bottles_from_state_key, is_solved, state_key_from_bottles


class _AstarOutcome(NamedTuple):
    path: Optional[Tuple[Move, ...]]
    states_in_g_score: int
    pops: int
    stop_reason: str


def _run_astar(
    start: StateKey,
    max_states: Optional[int],
    *,
    heuristic_fn: Callable[[StateKey], int],
    weight: float,
    sort_successors: bool,
    debug: bool,
    debug_progress_every: int,
    debug_successors_sample: int,
) -> _AstarOutcome:
    if is_solved(bottles_from_state_key(start)):
        if debug:
            print("[debug] already solved — no moves needed")
        return _AstarOutcome((), 1, 0, "already_solved")

    if debug:
        debug_print_state(start, "initial state (A* start)")
        if debug_successors_sample > 0:
            debug_print_successors_sample(start, debug_successors_sample)
        cap = max_states if max_states is not None else "unlimited"
        print(
            "[debug] A*: f = g + weight*h; "
            f"weight={weight}  h0={heuristic_fn(start)}  "
            f"max_expansions={cap}"
        )

    g_score: dict[StateKey, int] = {start: 0}
    parent: ParentMap = {}
    tie = 0
    h0 = heuristic_fn(start)
    open_heap: List[Tuple[float, int, int, StateKey]] = [
        (g_score[start] + weight * h0, g_score[start], tie, start),
    ]
    tie += 1
    pops = 0

    while open_heap:
        if max_states is not None and pops >= max_states:
            if debug:
                print(
                    f"[debug] STOP: A* expansion cap {max_states} reached "
                    f"(g_score size={len(g_score)}, pops={pops})."
                )
            return _AstarOutcome(
                None, len(g_score), pops, "max_states_cap"
            )

        f, g, _, current = heapq.heappop(open_heap)
        best_g = g_score.get(current, math.inf)
        if g != best_g:
            continue
        pops += 1
        if debug and debug_progress_every > 0 and pops % debug_progress_every == 0:
            hc = heuristic_fn(current)
            print(
                f"[debug] A* progress: pops={pops}  "
                f"g_score={len(g_score)}  f={f:.1f}  g={g}  "
                f"h={hc}  w*h={f - g:.1f}"
            )

        if is_solved(bottles_from_state_key(current)):
            if debug:
                print(
                    f"[debug] GOAL popped after {pops} expansions, "
                    f"g={g}, g_score entries={len(g_score)}"
                )
                debug_print_state(current, "goal state")
            path = reconstruct_path(start, current, parent)
            return _AstarOutcome(path, len(g_score), pops, "goal")

        succs = list(iter_successors(current))
        if sort_successors:
            succs.sort(key=lambda t: heuristic_fn(t[0]))

        for next_key, move in succs:
            ng = g + 1
            if ng >= g_score.get(next_key, math.inf):
                continue
            g_score[next_key] = ng
            parent[next_key] = (current, move)
            hn = heuristic_fn(next_key)
            fn = ng + weight * hn
            heapq.heappush(open_heap, (fn, ng, tie, next_key))
            tie += 1

    if debug:
        print(
            f"[debug] STOP: A* open set empty — no goal reachable "
            f"(g_score size={len(g_score)}, pops={pops})"
        )
    return _AstarOutcome(None, len(g_score), pops, "empty_queue")


def solve_astar(
    bottles: Sequence[Bottle],
    max_states: Optional[int] = None,
    *,
    heuristic: str = "sum",
    weight: float = 1.25,
    sort_successors: bool = True,
    debug: bool = False,
    debug_progress_every: int = 50_000,
    debug_successors_sample: int = 40,
) -> SolveResult:
    """
    A* with ``f = g + weight * h``. Default ``heuristic="sum"`` works well on large levels.
    ``max_states`` limits heap **pops** (expansions).
    """
    initial = tuple(bottles)
    start = state_key_from_bottles(initial)
    if heuristic == "sum":
        hfn = heuristic_sum_bottles_per_color
    elif heuristic == "max":
        hfn = heuristic_max_bottles_per_color
    else:
        raise ValueError("heuristic must be 'sum' or 'max'")

    out = _run_astar(
        start,
        max_states=max_states,
        heuristic_fn=hfn,
        weight=weight,
        sort_successors=sort_successors,
        debug=debug,
        debug_progress_every=debug_progress_every,
        debug_successors_sample=debug_successors_sample,
    )
    if out.path is not None:
        return SolveResult(
            True,
            out.path,
            states_visited=out.states_in_g_score,
            dequeues=out.pops,
            stop_reason=out.stop_reason,
        )
    return SolveResult(
        False,
        (),
        states_visited=out.states_in_g_score,
        dequeues=out.pops,
        stop_reason=out.stop_reason,
    )
