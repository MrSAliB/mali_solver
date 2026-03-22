from __future__ import annotations

from typing import Tuple

from mali_solver.bottle import Bottle

CAPACITY = 4

_BOTTOM_TO_TOP = (
    ("light_blue", "gray", "orange", "green"),
    ("green", "dark_blue", "pink", "dark_blue"),
    ("dark_blue", "gray", "gray", "light_blue"),
    ("pink", "light_blue", "yellow", "light_blue"),
    ("red", "orange", "orange", "dark_purple"),
    ("green", "green", "red", "red"),
    ("ocean_blue", "pink", "ocean_blue", "ocean_blue"),
    ("dark_purple", "yellow", "red", "purple"),
    ("dark_blue", "pink", "gray", "purple"),
    ("dark_purple", "dark_purple", "purple", "yellow"),
    ("purple", "ocean_blue", "yellow", "orange"),
    (),
    (),
)


def level_145_bottles() -> Tuple[Bottle, ...]:
    return tuple(
        Bottle.from_bottom_to_top(CAPACITY, list(layers)) if layers else Bottle(CAPACITY, ())
        for layers in _BOTTOM_TO_TOP
    )
