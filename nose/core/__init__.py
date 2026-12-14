"""Legacy import path kept as a thin wrapper over :mod:`mazegen`."""

from .Maze import (
    MazeError, MazeDirection,
    MazeCell, Maze,
    CARDINAL_DIRECTIONS, 
    Direction, STEP,
    DIRECTION_LETTER
)

__all__ = [
    "MazeError",
    "MazeDirection",
    "MazeCell",
    "Maze",
    "CARDINAL_DIRECTIONS",
    "Direction",
    "STEP",
    "DIRECTION_LETTER"
]
