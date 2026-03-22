from __future__ import annotations

from collections import deque
from typing import Deque, NamedTuple, Optional, Sequence, Set, Tuple

from mali_solver.bottle import Bottle
from mali_solver.debug_print import debug_print_state, debug_print_successors_sample
from mali_solver.graph import iter_successors, reconstruct_path
from mali_solver.models import Move, ParentMap, SolveResult
from mali_solver.state import StateKey, bottles_from_state_key, is_solved, state_key_from_bottles


class _BfsOutcome(NamedTuple):
    path: Optional[Tuple[Move, ...]]
    states_visited: int
    dequeues: int
    stop_reason: str


def _run_bfs(
    start: StateKey,
    max_states: Optional[int],
    *,
    debug: bool,
    debug_progress_every: int,
    debug_successors_sample: int,
) -> _BfsOutcome:
    if is_solved(bottles_from_state_key(start)):
        if debug:
            print("[debug] already solved — no moves needed")
        return _BfsOutcome((), len({start}), 0, "already_solved")

    if debug:
        debug_print_state(start, "initial state (BFS start)")
        if debug_successors_sample > 0:
            debug_print_successors_sample(start, debug_successors_sample)
        cap = max_states if max_states is not None else "unlimited"
        print(
            "[debug] BFS: each board position is visited at most once "
            f"(no infinite loops). max_unique_states={cap}"
        )

    visited: Set[StateKey] = {start}
    parent: ParentMap = {}
    queue: Deque[StateKey] = deque([start])
    expansions = 0

    while queue:
        if max_states is not None and len(visited) >= max_states:
            if debug:
                print(
                    f"[debug] STOP: stored {max_states} unique positions "
                    f"(cap). queue_left={len(queue)}, dequeues={expansions}. "
                    "This is a budget limit, not 'N moves' of the answer."
                )
            return _BfsOutcome(
                None, len(visited), expansions, "max_states_cap"
            )

        current = queue.popleft()
        expansions += 1
        if debug and debug_progress_every > 0 and expansions % debug_progress_every == 0:
            print(
                f"[debug] progress: dequeues={expansions}  "
                f"visited={len(visited)}  queue={len(queue)}"
            )

        for next_key, move in iter_successors(current):
            if next_key in visited:
                continue
            visited.add(next_key)
            parent[next_key] = (current, move)

            if is_solved(bottles_from_state_key(next_key)):
                if debug:
                    print(
                        f"[debug] GOAL reached after {expansions} dequeues, "
                        f"{len(visited)} unique positions stored"
                    )
                    debug_print_state(next_key, "goal state")
                path = reconstruct_path(start, next_key, parent)
                return _BfsOutcome(path, len(visited), expansions, "goal")

            queue.append(next_key)

    if debug:
        print(
            f"[debug] STOP: queue empty — searched entire reachable component "
            f"({len(visited)} unique positions, {expansions} dequeues). "
            "No goal exists under this model."
        )
    return _BfsOutcome(None, len(visited), expansions, "empty_queue")


def solve_bruteforce(
    bottles: Sequence[Bottle],
    max_states: Optional[int] = None,
    *,
    debug: bool = False,
    debug_progress_every: int = 50_000,
    debug_successors_sample: int = 40,
) -> SolveResult:
    """
    Breadth-first search: shortest move count, but the frontier grows quickly on
    large levels. ``max_states`` caps **unique** board positions stored.
    """
    initial = tuple(bottles)
    start = state_key_from_bottles(initial)
    out = _run_bfs(
        start,
        max_states=max_states,
        debug=debug,
        debug_progress_every=debug_progress_every,
        debug_successors_sample=debug_successors_sample,
    )
    if out.path is not None:
        return SolveResult(
            True,
            out.path,
            states_visited=out.states_visited,
            dequeues=out.dequeues,
            stop_reason=out.stop_reason,
        )
    return SolveResult(
        False,
        (),
        states_visited=out.states_visited,
        dequeues=out.dequeues,
        stop_reason=out.stop_reason,
    )
