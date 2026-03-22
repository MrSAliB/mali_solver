from __future__ import annotations

import argparse

from mali_solver.astar_search import solve_astar
from mali_solver.bfs_search import solve_bruteforce
from mali_solver.level_145 import level_145_bottles


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Solve Water Sort level 145 (A* or BFS over board states)."
    )
    parser.add_argument(
        "--algorithm",
        choices=("astar", "bfs"),
        default="astar",
        help=(
            "astar (default): A* with a consolidation heuristic — usually far fewer "
            "expansions than BFS when the solution is short. "
            "bfs: breadth-first search (optimal move count, huge frontier on big levels)."
        ),
    )
    parser.add_argument(
        "--max-states",
        type=int,
        default=None,
        metavar="N",
        help=(
            "astar: max heap pops (expansions). bfs: max unique positions stored. "
            "Not a cap on solution length. Default: no cap."
        ),
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Print solver diagnostics (initial state, sample moves, progress, stop reason).",
    )
    parser.add_argument(
        "--debug-progress-every",
        type=int,
        default=50_000,
        metavar="N",
        help="With --debug, log progress every N dequeues (default: 50000).",
    )
    parser.add_argument(
        "--debug-successors",
        type=int,
        default=40,
        metavar="K",
        help="With --debug, show up to K legal moves from the initial state (default: 40).",
    )
    parser.add_argument(
        "--heuristic",
        choices=("sum", "max"),
        default="sum",
        help=(
            "A* only: sum = stronger (default), max = weaker lower-bound style. "
            "Use max with --weight 1.0 for closest-to-BFS optimal behavior."
        ),
    )
    parser.add_argument(
        "--weight",
        type=float,
        default=1.25,
        metavar="W",
        help=(
            "A* only: f = g + W*h. Values >1 search faster but the path may be longer "
            "than optimal. Default 1.25."
        ),
    )
    parser.add_argument(
        "--no-sort-successors",
        action="store_true",
        help="A* only: disable sorting moves by heuristic (slightly faster per node).",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    bottles = level_145_bottles()
    print("Starting to solve level 145...")
    print(f"Algorithm: {args.algorithm}")
    if args.algorithm == "astar":
        print(f"A* heuristic: {args.heuristic}, weight: {args.weight}")
    print(f"Limit (--max-states): {args.max_states}")
    print(f"Bottles: {bottles}")
    print("Solving...")
    if args.algorithm == "astar":
        result = solve_astar(
            bottles,
            max_states=args.max_states,
            heuristic=args.heuristic,
            weight=args.weight,
            sort_successors=not args.no_sort_successors,
            debug=args.debug,
            debug_progress_every=args.debug_progress_every,
            debug_successors_sample=args.debug_successors,
        )
    else:
        result = solve_bruteforce(
            bottles,
            max_states=args.max_states,
            debug=args.debug,
            debug_progress_every=args.debug_progress_every,
            debug_successors_sample=args.debug_successors,
        )
    print(
        f"Search finished: stop_reason={result.stop_reason!r}, "
        f"unique_positions={result.states_visited}, "
        f"expanded_positions={result.dequeues}"
    )
    if result.solved:
        print(f"Solved in {len(result.moves)} moves:")
        for k, m in enumerate(result.moves, start=1):
            print(f"  {k}. {m.src + 1} -> {m.dst + 1}")
    else:
        if result.stop_reason == "max_states_cap":
            print(
                "Stopped because --max-states cap was reached. "
                "For A* this is an expansion limit; for BFS it is a unique-state limit. "
                "Try a larger value or remove the cap."
            )
        elif result.stop_reason == "empty_queue":
            print(
                "Exhausted all reachable positions: under the current pour rules and "
                "level data, no solved state exists in this search space."
            )
        else:
            print("No solution found.")
