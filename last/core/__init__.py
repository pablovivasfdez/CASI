"""Legacy import path kept as a thin wrapper over :mod:`mazegen`."""

from .MazeController import (
    MazeError, MazeDirection,
    MazeCell, Maze,
    CARDINAL_DIRECTIONS
)

__all__ = [
    "MazeError",
    "MazeDirection",
    "MazeCell",
    "MazeController",
    "CARDINAL_DIRECTIONS"
]
