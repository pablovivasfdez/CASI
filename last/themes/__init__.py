"""Colour theme helpers kept for backward-compatible imports."""
"""Compatibility exports for the terminal colour themes."""
from .MazeTheme import (
    MazeThemes, ColorType, MazeThemePalette,
    MazeThemeRenderers, MazeTheme, RESET,
    DEFAULT_THEME, MAZE_THEMES,
    MAZE_RENDERERS, DEFAULT_RENDERER
)

__all__ = [
    "MazeThemes",
    "ColorType",
    "MazeThemePalette",
    "MazeThemeRenderers",
    "MazeTheme",
    "RESET",
    "DEFAULT_THEME",
    "MAZE_THEMES",
    "DEFAULT_RENDERER",
    "MAZE_RENDERERS",
]