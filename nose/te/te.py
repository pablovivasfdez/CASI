"""Temas de color del laberinto (compatible con Python 3.10+)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import Final, Mapping

try:
    from enum import StrEnum  # Python 3.11+
except ImportError:  # Python 3.10
    class StrEnum(str, Enum):  # type: ignore[no-redef]
        """Equivalente mínimo de StrEnum para Python 3.10."""

        def __str__(self) -> str:
            return str(self.value)


class MazeThemeEnum(StrEnum):
    """Temas disponibles."""
    MIDNIGHT_CYBER = "midnight"
    OBSIDIAN_NEON = "obsidian"
    ARCTIC_42 = "arctic"
    SOLAR_POP = "solar"
    OCEAN_42 = "ocean"
    SYNTHWAVE_42 = "synthwave"


class MazeRendererEnum(StrEnum):
    """Renderers disponibles."""
    TERMINAL = "terminal"
    MINILIBX = "minilibx"


class ColorType(StrEnum):
    """Huecos de color de una paleta."""
    SEED = "seed"
    WALL = "wall"
    OUTER = "outer"
    FLOOR = "floor"
    BACKGROUND = "background"
    END = "end"
    START = "start"
    PATH = "path"


@dataclass(frozen=True)
class MazeThemePalette:
    """Colores de un tema para un renderer.

    Terminal: enteros 0-255 (paleta ANSI de 256 colores).
    MiniLibX: strings hexadecimales "#RRGGBB".
    """
    name: str
    seed: str | int
    wall: str | int
    outer: str | int
    floor: str | int
    background: str | int
    end: str | int
    start: str | int
    path: str | int

    def get(self, color_type: ColorType) -> str | int:
        """Devuelve el color asociado a un hueco (pared, suelo...)."""
        return getattr(self, color_type.value)


@dataclass(frozen=True)
class MazeTheme:
    """Un tema con una paleta por renderer.

    Uso:
        theme = MAZE_THEMES["midnight"]
        palette = theme.get_palette(MazeRendererEnum.TERMINAL)
        wall = palette.get(ColorType.WALL)
    """
    name: MazeThemeEnum
    palettes: Mapping[MazeRendererEnum, MazeThemePalette]

    def get_palette(self, renderer: MazeRendererEnum) -> MazeThemePalette:
        """Devuelve la paleta del renderer indicado."""
        return self.palettes[renderer]


def _build_theme(
    name: MazeThemeEnum,
    minilibx: dict[str, str],
    terminal: dict[str, int],
) -> MazeTheme:
    """Crea un tema a partir de sus dos paletas."""
    return MazeTheme(
        name=name,
        palettes=MappingProxyType({
            MazeRendererEnum.MINILIBX: MazeThemePalette(
                name=name.value, **minilibx
            ),
            MazeRendererEnum.TERMINAL: MazeThemePalette(
                name=name.value, **terminal
            ),
        }),
    )


# Los valores de terminal que valían 0 (negro) los he sustituido por el
# color de 256 más cercano a la paleta MiniLibX. Son aproximados: ajústalos
# a ojo cuando veas el laberinto dibujado.
MIDNIGHT_CYBER_THEME: Final[MazeTheme] = _build_theme(
    MazeThemeEnum.MIDNIGHT_CYBER,
    minilibx=dict(
        background="#0B1020", outer="#151B2E", floor="#111827",
        wall="#00E5FF", seed="#7C3AED", start="#22C55E",
        end="#F59E0B", path="#A78BFA",
    ),
    terminal=dict(
        background=51, outer=46, floor=226, wall=201,
        seed=231, start=82, end=208, path=141,
    ),
)
OBSIDIAN_NEON_THEME: Final[MazeTheme] = _build_theme(
    MazeThemeEnum.OBSIDIAN_NEON,
    minilibx=dict(
        background="#09090B", outer="#18181B", wall="#22C55E",
        floor="#111113", seed="#F59E0B", start="#06B6D4",
        end="#EF4444", path="#E879F9",
    ),
    terminal=dict(
        background=46, outer=51, floor=196, wall=226,
        seed=255, start=38, end=203, path=177,
    ),
)
ARCTIC_42_THEME: Final[MazeTheme] = _build_theme(
    MazeThemeEnum.ARCTIC_42,
    minilibx=dict(
        background="#F8FAFC", outer="#E2E8F0", floor="#FFFFFF",
        wall="#2563EB", seed="#06B6D4", start="#16A34A",
        end="#DC2626", path="#7C3AED",
    ),
    terminal=dict(
        background=33, outer=34, floor=160, wall=45,
        seed=220, start=34, end=160, path=93,
    ),
)
SOLAR_POP_THEME: Final[MazeTheme] = _build_theme(
    MazeThemeEnum.SOLAR_POP,
    minilibx=dict(
        background="#FFF7ED", outer="#FED7AA", floor="#FFFBEB",
        wall="#EA580C", seed="#7C3AED", start="#16A34A",
        end="#DC2626", path="#2563EB",
    ),
    terminal=dict(
        background=208, outer=34, floor=160, wall=129,
        seed=220, start=34, end=160, path=63,
    ),
)
OCEAN_42_THEME: Final[MazeTheme] = _build_theme(
    MazeThemeEnum.OCEAN_42,
    minilibx=dict(
        background="#071E26", outer="#0B3C49", floor="#0F172A",
        wall="#22D3EE", seed="#38BDF8", start="#2DD4BF",
        end="#FB7185", path="#FACC15",
    ),
    terminal=dict(
        background=45, outer=49, floor=203, wall=81,
        seed=231, start=43, end=204, path=220,
    ),
)
SYNTHWAVE_42_THEME: Final[MazeTheme] = _build_theme(
    MazeThemeEnum.SYNTHWAVE_42,
    minilibx=dict(
        background="#120A1F", outer="#2A1638", floor="#1B1030",
        wall="#FF2BD6", seed="#7C3AED", start="#00F5D4",
        end="#FF6B35", path="#FDE047",
    ),
    terminal=dict(
        background=200, outer=51, floor=208, wall=129,
        seed=231, start=50, end=202, path=227,
    ),
)

MAZE_THEMES: Final[dict[MazeThemeEnum, MazeTheme]] = {
    theme.name: theme
    for theme in (
        MIDNIGHT_CYBER_THEME, OBSIDIAN_NEON_THEME, ARCTIC_42_THEME,
        SOLAR_POP_THEME, OCEAN_42_THEME, SYNTHWAVE_42_THEME,
    )
}
DEFAULT_MAZE_THEME: Final[MazeThemeEnum] = MazeThemeEnum.MIDNIGHT_CYBER
MAZE_RENDERERS: Final[tuple[str, ...]] = tuple(
    item.value for item in MazeRendererEnum
)
DEFAULT_MAZE_RENDERER: Final[MazeRendererEnum] = MazeRendererEnum.TERMINAL
RESET: Final[str] = "\x1b[0m"
