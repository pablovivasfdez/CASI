"""Legacy import path kept as a thin wrapper over :mod:`mazegen`."""

from .Maze import (
    MazeError, MazeDirection,
    MazeCell, Maze,
    CARDINAL_DIRECTIONS, 
    Direction
)

__all__ = [
    "MazeError",
    "MazeDirection",
    "MazeCell",
    "Maze",
    "CARDINAL_DIRECTIONS",
    "Direction"
]
