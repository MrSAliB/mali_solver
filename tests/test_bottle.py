import pytest

from mali_solver.bottle import Bottle


def test_pour_to_empty_destination() -> None:
    a = Bottle.from_bottom_to_top(4, ["red", "blue", "blue"])
    b = Bottle(4, ())
    out = a.pour_to(b)
    assert out is not None
    na, nb = out
    assert na.colors == ("red",)
    assert nb.colors == ("blue", "blue")


def test_pour_matching_tops() -> None:
    a = Bottle.from_bottom_to_top(4, ["green", "red", "red"])
    b = Bottle.from_bottom_to_top(4, ["red"])
    na, nb = a.pour_to(b)
    assert na.colors == ("green",)
    assert nb.colors == ("red", "red", "red")


def test_pour_rejects_mismatch() -> None:
    a = Bottle.from_bottom_to_top(4, ["red"])
    b = Bottle.from_bottom_to_top(4, ["blue"])
    assert a.pour_to(b) is None


def test_capacity_enforced() -> None:
    with pytest.raises(ValueError):
        Bottle(2, ("a", "b", "c"))
