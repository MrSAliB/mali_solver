from mali_solver.bottle import Bottle
from mali_solver.heuristics import heuristic_max_bottles_per_color
from mali_solver.state import state_key_from_bottles
from mali_solver.bfs_search import solve_bruteforce
from mali_solver.astar_search import solve_astar


def test_already_solved() -> None:
    bottles = (
        Bottle.from_bottom_to_top(2, ["r", "r"]),
        Bottle.from_bottom_to_top(2, ["b", "b"]),
        Bottle(2, ()),
    )
    r = solve_bruteforce(bottles)
    assert r.solved and r.moves == () and r.stop_reason == "already_solved"


def test_shortest_sort_three_bottles() -> None:
    bottles = (
        Bottle.from_bottom_to_top(2, ["r", "b"]),
        Bottle.from_bottom_to_top(2, ["r", "b"]),
        Bottle(2, ()),
    )
    r = solve_bruteforce(bottles)
    assert r.solved
    assert len(r.moves) > 0
    state = list(bottles)
    for m in r.moves:
        p = state[m.src].pour_to(state[m.dst])
        assert p is not None
        state[m.src], state[m.dst] = p
    for b in state:
        assert b.is_solved_bottle()


def test_heuristic_zero_when_solved() -> None:
    bottles = (
        Bottle.from_bottom_to_top(2, ["r", "r"]),
        Bottle.from_bottom_to_top(2, ["b", "b"]),
        Bottle(2, ()),
    )
    k = state_key_from_bottles(bottles)
    assert heuristic_max_bottles_per_color(k) == 0


def test_astar_matches_bfs_move_count_on_tiny() -> None:
    bottles = (
        Bottle.from_bottom_to_top(2, ["r", "b"]),
        Bottle.from_bottom_to_top(2, ["r", "b"]),
        Bottle(2, ()),
    )
    r_bfs = solve_bruteforce(bottles)
    r_astar = solve_astar(bottles, heuristic="max", weight=1.0)
    assert r_bfs.solved and r_astar.solved
    assert len(r_bfs.moves) == len(r_astar.moves)
