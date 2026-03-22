from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple


@dataclass(frozen=True)
class Bottle:
    capacity: int
    colors: Tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if self.capacity < 0:
            raise ValueError("capacity must be non-negative")
        if len(self.colors) > self.capacity:
            raise ValueError("colors length exceeds capacity")
        object.__setattr__(self, "colors", tuple(self.colors))

    @classmethod
    def from_bottom_to_top(cls, capacity: int, colors: List[str]) -> "Bottle":
        return cls(capacity=capacity, colors=tuple(c.lower() for c in colors))

    def empty_slots(self) -> int:
        return self.capacity - len(self.colors)

    def is_empty(self) -> bool:
        return len(self.colors) == 0

    def is_full(self) -> bool:
        return len(self.colors) == self.capacity

    def top_color(self) -> Optional[str]:
        return self.colors[-1] if self.colors else None

    def is_uniform(self) -> bool:
        if self.is_empty():
            return True
        return len(set(self.colors)) == 1

    def is_solved_bottle(self) -> bool:
        return self.is_empty() or (self.is_full() and self.is_uniform())

    def pour_to(self, other: "Bottle") -> Optional[Tuple["Bottle", "Bottle"]]:
        if self.is_empty() or other.empty_slots() < 1:
            return None
        top = self.top_color()
        assert top is not None
        if not other.is_empty() and other.top_color() != top:
            return None
        take = 0
        for i in range(len(self.colors) - 1, -1, -1):
            if self.colors[i] != top:
                break
            take += 1
        move = min(take, other.empty_slots())
        if move < 1:
            return None
        new_from = type(self)(
            self.capacity, self.colors[: len(self.colors) - move]
        )
        new_to = type(self)(
            other.capacity,
            other.colors + (top,) * move,
        )
        return new_from, new_to
