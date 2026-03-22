# mali_solver

Python solver for **Water Sort Puzzle**–style games: bottles with layered colors, pours that move the top block of matching color, and a goal where each non-empty bottle is full of a single color.

## Requirements

- Python 3.10+

## Install

From the project root:

```bash
pip install -e ".[dev]"
```

## Project layout

| Module | Role |
|--------|------|
| `mali_solver/bottle.py` | `Bottle`: capacity and bottom→top colors; `pour_to` implements game physics. |
| `mali_solver/state.py` | `StateKey` encoding and helpers: `state_key_from_bottles`, `bottles_from_state_key`, `is_solved`. |
| `mali_solver/models.py` | `Move`, `SolveResult`, and the parent-map type used when reconstructing paths. |
| `mali_solver/graph.py` | Legal moves: `try_pour`, `iter_successors`, `reconstruct_path`. |
| `mali_solver/heuristics.py` | A* estimates: `heuristic_max_bottles_per_color`, `heuristic_sum_bottles_per_color`. |
| `mali_solver/debug_print.py` | Optional `[debug]` printing for states and successor samples. |
| `mali_solver/bfs_search.py` | Breadth-first search (`solve_bruteforce`): **optimal** move count, large frontier on big levels. |
| `mali_solver/astar_search.py` | Weighted A* (`solve_astar`): **default** for level 145–sized puzzles. |
| `mali_solver/level_145.py` | Example level factory: `level_145_bottles()`. |
| `mali_solver/cli.py` | Command-line entry (`build_parser`, `main`). |

## Command line

```bash
python -m mali_solver
```

Or, after install:

```bash
mali-solve
```

Useful flags:

- `--algorithm astar` (default) or `bfs`
- `--heuristic sum` (default) or `max` (A* only)
- `--weight W` — A* uses `f = g + W * h` (default `1.25`)
- `--max-states N` — for A*, caps **heap expansions**; for BFS, caps **unique board positions**
- `--debug` — prints diagnostics

Example:

```bash
python -m mali_solver --algorithm astar --heuristic sum --weight 1.25
```

## Library usage

```python
from mali_solver import Bottle, solve_astar, state_key_from_bottles

bottles = (
    Bottle.from_bottom_to_top(4, ["a", "b", "a", "b"]),
    Bottle(4, ()),
    # ...
)
result = solve_astar(bottles, heuristic="sum", weight=1.25)
if result.solved:
    for m in result.moves:
        print(m.src, "->", m.dst)
```

Layers in `Bottle.from_bottom_to_top(capacity, [...])` are **bottom → top** (index `0` is the bottom of the glass).

## Tests

```bash
pytest
```

## Notes

- **BFS** explores in order of increasing move count and is optimal in move length, but the state space grows quickly.
- **A* with `heuristic="sum"`** usually finds solutions with far fewer expansions than BFS on large levels; `heuristic="max"` is weaker and closer to a conservative lower bound.
- **`--max-states`** is not a limit on solution length; it is a search budget (expansions for A*, unique states for BFS).
