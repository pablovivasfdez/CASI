"""Colour theme helpers kept for backward-compatible imports."""
"""Compatibility exports for the terminal colour themes."""
from .MazeTheme import (
    ColorType, MazeThemePalette,
    MazeTheme, RESET,
    MAZE_THEMES,
    MAZE_RENDERERS,
)

__all__ = [
    "ColorType",
    "MazeThemePalette",
    "MazeTheme",
    "RESET",
    "MAZE_THEMES",
    "MAZE_RENDERERS",
]