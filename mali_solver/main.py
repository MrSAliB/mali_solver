"""Backward-compatible module: prefer ``python -m mali_solver`` or ``mali-solve``."""

from mali_solver.cli import main

if __name__ == "__main__":
    main()
