from __future__ import annotations
from enum import StrEnum
from typing import Final, Mapping
from types import MappingProxyType
from dataclasses import dataclass


class MazeThemes(StrEnum):
    """List of available maze themes."""
    MIDNIGHT_CYBER = "midnight"
    OBSIDIAN_NEON = "obsidian"
    ARCTIC_42 = "arctic"
    SOLAR_POP = "solar"
    OCEAN_42 = "ocean"
    SYNTHWAVE_42 = "synthwave"


class MazeThemeRenderers(StrEnum):
    """List of available maze renderers."""
    TERMINAL = "terminal"
    MINILIBX = "minilibx"


class ColorType(StrEnum):
    """Types of colors used to render the maze."""
    """Legacy names for the colour slots of a theme."""
    SEED = "seed"
    WALL = "wall"
    OUTER = "outer"
    FLOOR = "floor"
    BACKGROUND = "background"
    END = "end"
    START = "start"
    PATH = "path"


# Los objetos creados con esa clase son inmutables: una vez creados, no puedes modificar sus atributos.
# Si en el menu hay que modificar themes habria que establecerlo en False o buscar otra frorma.
@dataclass(frozen=True)
class MazeThemePalette:
    """Color palette used to render a maze."""
    """Colores ANSI (índice de 256 colores) de un tema."""

    name: str
    seed: str | int
    wall: str | int
    outer: str | int
    floor: str | int
    background: str | int
    end: str | int
    start: str | int
    path: str | int

    def get(self, color_type: ColorType) -> str:
        """Return the hexadecimal color for a given color type.
        SIRVE PARA OBTENER EL COLOR CORRESPONDIENTE AL TIPO DE CELDA QUE HAYA QUE PINTAR PARA PINTARLA."""
        return getattr(self, color_type.value)

@dataclass(frozen=True)
class MazeTheme:
    """
    Usage:
        theme = MAZE_THEMES[MazeThemes.MIDNIGHT_CYBER]
        palette = theme.get_palette(MazeThemeRenderers.MINILIBX)
        wall_color = palette.get(ColorType.WALL)
    """
    name: MazeThemes
    palettes: Mapping[MazeThemeRenderers, MazeThemePalette]# este mapping puede fallar en el menu a la hora de modificarlo

    def get_palette(self, renderer: MazeThemeRenderers) -> MazeThemePalette:
        return self.palettes[renderer]


MIDNIGHT_CYBER_MINILIBX_PALETTE: Final[
    MazeThemePalette
] = MazeThemePalette(
    name=MazeThemes.MIDNIGHT_CYBER,
    background="#0B1020",
    outer="#151B2E",
    floor="#111827",
    wall="#00E5FF",
    seed="#7C3AED",
    start="#22C55E",
    end="#F59E0B",
    path="#A78BFA",# si violeta-suave no sirve, probar con -> Rosa-Neon(#F472B6), Cian-Claro(#67E8F9), Púrpura-Brillante(#C084FC)
)
MIDNIGHT_CYBER_TERMINAL_PALETTE: Final[
    MazeThemePalette
] = MazeThemePalette(
    name=MazeThemes.MIDNIGHT_CYBER,
    background=51,
    outer=46,
    floor=226,
    wall=201,
    seed=231,
    start=82,
    end=208,
    path=141,
)
MIDNIGHT_CYBER_THEME: Final[MazeTheme] = MazeTheme(
    name=MazeThemes.MIDNIGHT_CYBER,
    palettes=MappingProxyType({
        MazeThemeRenderers.MINILIBX: MIDNIGHT_CYBER_MINILIBX,
        MazeThemeRenderers.TERMINAL: MIDNIGHT_CYBER_TERMINAL,
    })
)
OBSIDIAN_NEON_MINILIBX_PALETTE: Final[
    MazeThemePalette
] = MazeThemePalette(
    name=MazeThemes.OBSIDIAN_NEON,
    background="#09090B",
    outer="#18181B",
    wall="#22C55E",
    floor="#111113",
    seed="#F59E0B",
    start="#06B6D4",
    end="#EF4444",
    path="#E879F9",# si magenta-electrico no sirve, probar con Blanco-Plateado(#E4E4E7)
)
OBSIDIAN_NEON_TERMINAL_PALETTE: Final[
    MazeThemePalette
]= MazeThemePalette(
    name=MazeThemes.OBSIDIAN_NEON,
    background=46,
    outer=51,
    floor=196,
    wall=226,
    seed=255,
    start=0,
    end=0,
    path=0
)
OBSIDIAN_NEON_THEME: Final[MazeTheme] = MazeTheme(
    name=MazeThemes.OBSIDIAN_NEON,
    palettes=MappingProxyType({
        MazeThemeRenderers.MINILIBX: OBSIDIAN_NEON_MINILIBX,
        MazeThemeRenderers.TERMINAL: OBSIDIAN_NEON_TERMINAL,
    })
)
ARCTIC_42_MINILIBX_PALETTE: Final[
    MazeThemePalette
] = MazeThemePalette(
    name=MazeThemes.ARCTIC_42,
    background="#F8FAFC",
    outer="#E2E8F0",
    floor="#FFFFFF",
    wall="#2563EB",
    seed="#06B6D4",
    start="#16A34A",
    end="#DC2626",
    path="#7C3AED",# si violeta-intensio no sirve, probar con -> Magenta(#C026D3), VerdeAzuladoOscuro(#0F766E), GrisAzuladoOscuro(#475569)
)
ARCTIC_42_TERMINAL_PALETTE: Final[
    MazeThemePalette
] = MazeThemePalette(
    name=MazeThemes.ARCTIC_42,
    background=33,
    outer=34,
    floor=160,
    wall=45,
    seed=220,
    start=0,
    end=0,
    path=0
)
ARCTIC_42_THEME: Final[MazeTheme] = MazeTheme(
    name=MazeThemes.ARCTIC_42,
    palettes=MappingProxyType({
        MazeThemeRenderers.MINILIBX: ARCTIC_42_MINILIBX,
        MazeThemeRenderers.TERMINAL: ARCTIC_42_TERMINAL,
    })
)
SOLAR_POP_MINILIBX_PALETTE: Final[
    MazeThemePalette
] = MazeThemePalette(
    name=MazeThemes.SOLAR_POP,
    background="#FFF7ED",
    outer="#FED7AA",
    floor="#FFFBEB",
    wall="#EA580C",
    seed="#7C3AED",
    start="#16A34A",
    end="#DC2626",
    path="#2563EB",# si azul-intenso no sirve, probar con -> Cian-Oscuro(#0891B2), Indigo-Electrico(#4F46E5), VerdeAzuladoOscuro(#0F766E)
)
SOLAR_POP_TERMINAL_PALETTE: Final[
    MazeThemePalette
] = MazeThemePalette(
    name=MazeThemes.SOLAR_POP,
    background=208,
    outer=34,
    floor=160,
    wall=129,
    seed=220,
    start=0,
    end=0,
    path=0
)
SOLAR_POP_THEME: Final[MazeTheme] = MazeTheme(
    name=MazeThemes.SOLAR_POP,
    palettes=MappingProxyType({
        MazeThemeRenderers.MINILIBX: SOLAR_POP_MINILIBX,
        MazeThemeRenderers.TERMINAL: SOLAR_POP_TERMINAL,
    })
)
OCEAN_42_MINILIBX_PALETTE: Final[
    MazeThemePalette
] = MazeThemePalette(
    name=MazeThemes.OCEAN_42,
    background="#071E26",
    outer="#0B3C49",
    floor="#0F172A",
    wall="#22D3EE",
    seed="#38BDF8",
    start="#2DD4BF",
    end="#FB7185",
    path="#FACC15",# si amarillo-dorado no sirve, probar con -> Violeta luminoso(#C084FC), Naranja coral(#FB923C), Blanco azulado(#E2E8F0)
)
OCEAN_42_TERMINAL_PALETTE: Final[
    MazeThemePalette
] = MazeThemePalette(
    name=MazeThemes.OCEAN_42,
    background=45,
    outer=49,
    floor=203,
    wall=81,
    seed=231,
    start=0,
    end=0,
    path=0
)
OCEAN_42_THEME: Final[MazeTheme] = MazeTheme(
    name=MazeThemes.OCEAN_42,
    palettes=MappingProxyType({
        MazeThemeRenderers.MINILIBX: OCEAN_42_MINILIBX,
        MazeThemeRenderers.TERMINAL: OCEAN_42_TERMINAL,
    })
)
SYNTHWAVE_42_MINILIBX_PALETTE: Final[
    MazeThemePalette
] = MazeThemePalette(
    name=MazeThemes.SYNTHWAVE_42,
    background="#120A1F",
    outer="#2A1638",
    floor="#1B1030",
    wall="#FF2BD6",
    seed="#7C3AED",
    start="#00F5D4",
    end="#FF6B35",
    path="#FDE047",# si amarillo-neon no sirve, probar con -> VerdeLimaNeón(#A3FF12), Blanco(#FFFFFF), Magenta-Eléctrico(#FF4DFF)
)
SYNTHWAVE_42_TERMINAL_PALETTE: Final[
    MazeThemePalette
] = MazeThemePalette(
    name=MazeThemes.SYNTHWAVE_42,
    background=200,
    outer=51,
    floor=208,
    wall=129,
    seed=231,
    start=0,
    end=0,
    path=0
)
SYNTHWAVE_42_THEME: Final[MazeTheme] = MazeTheme(
    name=MazeThemes.SYNTHWAVE_42,
    palettes=MappingProxyType({
        MazeThemeRenderers.MINILIBX: SYNTHWAVE_42_MINILIBX_PALETTE,
        MazeThemeRenderers.TERMINAL: SYNTHWAVE_42_TERMINAL_PALETTE,
    })
)
MAZE_THEMES: Final[dict[MazeThemes, MazeTheme]] = {
    theme.name: theme
    for theme in (
        MIDNIGHT_CYBER_THEME, OBSIDIAN_NEON_THEME, ARCTIC_42_THEME,
        SOLAR_POP_THEME, OCEAN_42_THEME, SYNTHWAVE_42_THEME
    )
}
DEFAULT_MAZE_THEME: Final[MazeThemes] = MazeThemes.MIDNIGHT_CYBER
MAZE_RENDERERS: Final[tuple[MazeThemeRenderers, ...]] = (
    tuple(item.value for item in MazeThemeRenderers)
)
DEFAULT_MAZE_RENDERER: Final[MazeThemeRenderers] = MazeThemeRenderers.TERMINAL
RESET: Final[str] = "\x1b[0m"#sujeto a revision por renderer del maze, no del menu


class MazeTheme():
    """Identifiers for the available maze themes."""
    def __init__(
        self, maze_theme: MazeThemes = DEFAULT_MAZE_THEME,
        renderer_type: MazeThemeRenderers = DEFAULT_MAZE_RENDERER
    ):
        self._theme_name = maze_theme
        self._theme_renderer_type = renderer_type

    def get_maze_theme(self, theme_name: str) -> MazeThemePalette:
        """Return a palette by its identifier."""
        try:
            selected_maze_theme: dict[
                str, MazeThemePalette
            ] = MAZE_THEMES.get(theme_name.lower())
            return selected_maze_theme.get(self._theme_renderer_type)
        except Exception:
            avail = ", ".join(MAZE_THEMES)
            raise ValueError(
                f"Unknown palette '{theme_name}'. "
                f"Available maze themes: {avail}"
            )

    @property
    def theme_name(self) -> MazeThemes:
        """Return the name of the current maze theme."""
        return self._theme_name

    def set_theme_name(self, new_theme_name: MazeThemes) -> None:
        """Set a new maze theme name."""
        self._theme_name = new_theme_name

    @property
    def theme_renderer(self) -> MazeThemeRenderers:
        """Return the renderer type of the current maze theme."""
        return self._theme_renderer_type

    def set_theme_renderer(self, renderer_type: MazeThemeRenderers) -> None:
        """Set a new renderer type for the maze theme."""
        self._theme_renderer_type = renderer_type

    def next_theme(self, name: str) -> str:
        """Devuelve el siguiente tema de la lista, de forma circular.
        CUANDO USARLO: EL THEME PUEDE ESTAR EN MODO MANUAL,
        DONDE SOLOCAMBIA CUANDO SE INDICA EN EL MENU,
        O AUTOMATICO, DONDE CADA VISUALIZACION SE USA ESTA FUNCION PARA OBTENER EL SIGUIENTE Y USARLO.
        """
        try:
            index = MAZE_THEMES.keys().index(name.lower())
        except ValueError:
            index = -1
        return MAZE_THEMES.keys()[(index + 1) % len(MAZE_THEMES)]

    def paint_ansi(self, text: str, color: int, enabled: bool) -> str:
        """Aplica un color ANSI al texto si los colores están activos."""
        if not enabled:
            return text
        return f"\x1b[38;5;{color}m{text}{RESET}"
