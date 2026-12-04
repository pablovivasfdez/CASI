"""Configuration helpers kept for backward-compatible imports."""

from .AppConfig import (
    ConfigError, MazeConfigParser, MazeConfig
)

__all__ = ["ConfigError", "MazeConfig", "MazeConfigParser"]
