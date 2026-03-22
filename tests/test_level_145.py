from mali_solver.level_145 import CAPACITY, level_145_bottles


def test_level_145_shape() -> None:
    bottles = level_145_bottles()
    assert len(bottles) == 13
    assert all(b.capacity == CAPACITY for b in bottles)
    assert sum(len(b.colors) for b in bottles) == 11 * CAPACITY
