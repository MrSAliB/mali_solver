from __future__ import annotations

from typing import List

from mali_solver.graph import iter_successors
from mali_solver.state import StateKey


def format_state_lines(key: StateKey) -> List[str]:
    lines: List[str] = []
    for idx, (cap, cols) in enumerate(key):
        layers = list(cols)
        lines.append(
            f"  bottle {idx + 1:2d}  cap={cap}  bottom->top={layers}"
        )
    return lines


def tops_summary(key: StateKey) -> str:
    parts: List[str] = []
    for idx, (_, cols) in enumerate(key):
        top = cols[-1] if cols else "∅"
        parts.append(f"{idx + 1}:{top}")
    return "[" + ", ".join(parts) + "]"


def debug_print_state(key: StateKey, title: str) -> None:
    print(f"[debug] {title}")
    for line in format_state_lines(key):
        print(line)


def debug_print_successors_sample(state_key: StateKey, limit: int) -> None:
    print(f"[debug] up to {limit} legal moves from this state (src,dst are 1-based):")
    shown = 0
    for next_key, move in iter_successors(state_key):
        if shown >= limit:
            break
        print(
            f"  {shown + 1:3d}. pour {move.src + 1} -> {move.dst + 1}  |  "
            f"next visited bottle tops: {tops_summary(next_key)}"
        )
        shown += 1
    if shown == 0:
        print("  (no legal moves)")
    elif shown == limit:
        print(f"  ... (stopped after {limit} successors)")
