"""Modelo unificado del laberinto: mazegen (model) + clase Maze de la app.

Reúne en un solo fichero:
    - Errores, direcciones y celdas (antes en ``mazegen/model.py``).
    - La rejilla ``Maze`` con paredes coherentes y protección del patrón 42.
    - Utilidades de la app: configuración, tema, salida a fichero.
    - Análisis del laberinto: regiones, pasajes, bucles, callejones, 3x3.

El módulo se puede importar sin ``config`` ni ``themes``: solo se importan
(de forma perezosa) cuando se usa una ``MazeConfig`` o se cambia el tema.
Así el núcleo sigue siendo reutilizable como paquete independiente.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntFlag
from pathlib import Path
from typing import TYPE_CHECKING, Iterable, Iterator

if TYPE_CHECKING:
    from config import MazeConfig
    from themes import MazeTheme

ALL_WALLS: int = 0xF


# ---------------------------------------------------------------------------
# Errores
# ---------------------------------------------------------------------------
class MazeError(Exception):
    """Raised when a maze cannot be built, generated or solved."""


# ---------------------------------------------------------------------------
# Direcciones
# ---------------------------------------------------------------------------
class Direction(IntFlag):
    """Cardinal directions and their wall bits.

    El valor del enum es directamente el bit de la pared: North es el bit
    menos significativo y West el más significativo.
    """

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8

    @property
    def delta(self) -> tuple[int, int]:
        """Return the ``(dx, dy)`` offset for this direction."""
        try:
            return _DELTAS[int(self)]
        except KeyError:
            raise MazeError(f"Dirección no válida: {self!r}") from None

    @property
    def opposite(self) -> Direction:
        """Return the direction seen from the neighbouring cell."""
        try:
            return Direction(_OPPOSITES[int(self)])
        except KeyError:
            raise MazeError(f"Dirección no válida: {self!r}") from None


_DELTAS: dict[int, tuple[int, int]] = {
    1: (0, -1),
    2: (1, 0),
    4: (0, 1),
    8: (-1, 0),
}
_OPPOSITES: dict[int, int] = {1: 4, 2: 8, 4: 1, 8: 2}

# Alias para el nombre que usaba la versión de la app.
MazeDirection = Direction

CARDINAL_DIRECTIONS: tuple[Direction, ...] = (
    Direction.NORTH,
    Direction.EAST,
    Direction.SOUTH,
    Direction.WEST,
)

STEP: dict[str, tuple[int, int]] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}
LETTER_DIRECTION: dict[str, Direction] = {
    "N": Direction.NORTH,
    "E": Direction.EAST,
    "S": Direction.SOUTH,
    "W": Direction.WEST,
}
# Versión inversa (la que sugerías en tu comentario).
DIRECTION_LETTER: dict[Direction, str] = {
    direction: letter for letter, direction in LETTER_DIRECTION.items()
}


# ---------------------------------------------------------------------------
# Celda
# ---------------------------------------------------------------------------
@dataclass
class Cell:
    """A single maze cell.

    Attributes:
        walls: Bit mask where a set bit means a closed wall.
        visited: Generic visit marker available to generators/solvers.
        cell_type: Tipo de celda para colorear (pendiente de estudiar).
            TODO: usar ColorType.BACKGROUND cuando exista.
    """

    walls: int = ALL_WALLS
    visited: bool = False
    cell_type: str = ""

    def has_wall(self, direction: Direction) -> bool:
        """Return whether the wall in ``direction`` is closed.

        Ejemplo: walls = 1011 y comprobamos EAST (0010):
            1011 & 0010 = 0010 -> distinto de cero -> True (cerrada).
        """
        return bool(self.walls & int(direction))

    def add_wall(self, direction: Direction) -> None:
        """Close the wall in ``direction``.

        Ejemplo: 1101 | 0010 = 1111 (vuelve a cerrarse).
        """
        self.walls |= int(direction)

    def remove_wall(self, direction: Direction) -> None:
        """Open the wall in ``direction`` (desactivar un bit).

        Ejemplo: walls = 1111, ~EAST = ...1101 -> 1111 & ...1101 = 1101.
        """
        self.walls &= ~int(direction)

    def is_fully_closed(self) -> bool:
        """Return whether the four walls are closed."""
        return self.walls == ALL_WALLS

    def to_hex(self) -> str:
        """Return the wall mask as one uppercase hexadecimal digit."""
        return format(self.walls, "X")


# Alias para el nombre que usaba la versión de la app.
MazeCell = Cell


# ---------------------------------------------------------------------------
# Laberinto
# ---------------------------------------------------------------------------
class Maze:
    """Rectangular maze grid with coherent walls on both sides.

    Args:
        width: Number of cells in the horizontal axis.
        height: Number of cells in the vertical axis.
        entry: Entry coordinates as ``(x, y)``. Por defecto ``(0, 0)``.
        exit: Exit coordinates as ``(x, y)``. Por defecto la esquina
            opuesta.
        pattern42_cells: Coordinates that must remain fully closed.
        maze_config: Configuración de la app (opcional).
        output_file: Ruta del fichero de salida. Si es ``None`` se usa la
            de ``maze_config``.

    Raises:
        MazeError: If the dimensions, entry, exit or pattern are invalid.

    Attributes:
        shortest_path: Camino más corto en formato ``N/E/S/W``. Lo rellena
            quien resuelve el laberinto antes de llamar a ``build_output``.
    """

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int] | None = None,
        exit: tuple[int, int] | None = None,
        pattern42_cells: Iterable[tuple[int, int]] | None = None,
        maze_config: MazeConfig | None = None,
        output_file: str | Path | None = None,
    ) -> None:
        if width <= 0 or height <= 0:
            raise MazeError(
                "Las dimensiones del laberinto deben ser positivas."
            )
        self.width: int = width
        self.height: int = height
        self.entry: tuple[int, int] = (
            entry if entry is not None else (0, 0)
        )
        self.exit: tuple[int, int] = (
            exit if exit is not None else (width - 1, height - 1)
        )
        self.pattern42_cells: set[tuple[int, int]] = set(
            pattern42_cells or ()
        )
        self.grid: list[list[Cell]] = [
            [Cell() for _ in range(width)] for _ in range(height)
        ]
        self.shortest_path: str = ""
        self.output_file: str | Path | None = output_file

        self._maze_config: MazeConfig | None = maze_config
        self._theme: MazeTheme | None = None
        if maze_config is not None:
            if self.output_file is None:
                self.output_file = maze_config.output_file
            self._load_theme()

        # Valida entrada/salida/patrón y cierra por completo el logo 42.
        self._validate_layout()
        for position in self.pattern42_cells:
            self.get_cell(*position).walls = ALL_WALLS

    # -- Construcción -------------------------------------------------------
    @classmethod
    def from_config(cls, maze_conf: MazeConfig) -> Maze:
        """Construye el laberinto a partir de una ``MazeConfig``.

        El patrón 42 se calcula con :meth:`get_logo`. Si el logo pisa la
        entrada o la salida, el constructor lanza ``MazeError``.
        """
        logo = cls.get_logo(maze_conf.maze_height, maze_conf.maze_width)
        return cls(
            width=maze_conf.maze_width,
            height=maze_conf.maze_height,
            entry=maze_conf.maze_entry,
            exit=maze_conf.maze_exit,
            pattern42_cells=logo or (),
            maze_config=maze_conf,
        )

    @staticmethod
    def get_logo(height: int, width: int) -> list[tuple[int, int]] | None:
        """Return the cells that draw the ``42`` logo, or ``None``.

        Devuelve ``None`` si el laberinto es demasiado pequeño
        (alto < 7 o ancho < 9). Ojo: el orden de argumentos es
        ``(height, width)``.
        """
        if height < 7 or width < 9:
            return None
        middlex, middley = width // 2, height // 2
        values: list[tuple[int, int]] = []
        logo_positions = [
            (-1, 0), (-2, 0), (-3, 0), (-3, -1), (-3, -2), (-1, 1), (-1, 2),
            (1, 0), (2, 0), (3, 0), (3, -1), (3, -2), (2, -2), (1, -2),
            (1, 1), (1, 2), (2, 2), (3, 2),
        ]
        for dx, dy in logo_positions:
            x = middlex + dx
            y = middley + dy
            if 0 <= x < width and 0 <= y < height:
                values.append((x, y))
        return values

    # -- Configuración y tema -----------------------------------------------
    def get_maze_config(self) -> MazeConfig | None:
        """Return the app configuration, if any."""
        return self._maze_config

    def set_maze_config(self, maze_config: MazeConfig) -> None:
        """Replace the app configuration."""
        self._maze_config = maze_config

    def get_maze_theme(self) -> str:
        """Return the theme name stored in the configuration."""
        return self._require_config().maze_theme

    def set_maze_theme(self, maze_theme: str) -> None:
        """Change the theme name in the config and reload the theme."""
        self._require_config().maze_theme = maze_theme
        self._load_theme()

    @property
    def theme(self) -> MazeTheme | None:
        """Current theme object (``None`` without a configuration)."""
        return self._theme

    def _load_theme(self) -> None:
        # Import perezoso: mantiene el núcleo independiente de la app.
        from themes import MAZE_THEMES

        self._theme = MAZE_THEMES[self._require_config().maze_theme]

    def _require_config(self) -> MazeConfig:
        if self._maze_config is None:
            raise MazeError("Este laberinto no tiene configuración.")
        return self._maze_config

    # -- Validación y patrón 42 ---------------------------------------------
    @property
    def pattern42(self) -> set[tuple[int, int]]:
        """Alias for :attr:`pattern42_cells`."""
        return self.pattern42_cells

    def _validate_layout(self) -> None:
        for name, position in (
            ("entrada", self.entry),
            ("salida", self.exit),
        ):
            x, y = position
            if not self.is_inside(x, y):
                raise MazeError(
                    f"La {name} {position} está fuera del laberinto."
                )
        if self.entry == self.exit:
            raise MazeError(
                "La entrada y la salida deben ocupar celdas distintas."
            )
        for position in self.pattern42_cells:
            x, y = position
            if not self.is_inside(x, y):
                raise MazeError(
                    f"La celda 42 {position} está fuera del laberinto."
                )
            if position in (self.entry, self.exit):
                raise MazeError(
                    "La entrada y la salida no pueden formar parte del "
                    "patrón 42."
                )

    # -- Acceso a celdas -----------------------------------------------------
    def is_inside(self, x: int, y: int) -> bool:
        """Return whether the coordinates are inside the maze."""
        return 0 <= x < self.width and 0 <= y < self.height

    def get_cell(self, x: int, y: int) -> Cell:
        """Return the cell at ``(x, y)``.

        Raises:
            IndexError: If the coordinates are outside the maze.
        """
        if not self.is_inside(x, y):
            raise IndexError(
                f"Las coordenadas ({x}, {y}) están fuera del laberinto."
            )
        return self.grid[y][x]

    def get_neighbor(
        self,
        x: int,
        y: int,
        direction: Direction,
    ) -> tuple[int, int] | None:
        """Return the neighbouring coordinates, or ``None`` at the border."""
        dx, dy = direction.delta
        neighbor_x = x + dx
        neighbor_y = y + dy
        if not self.is_inside(neighbor_x, neighbor_y):
            return None
        return neighbor_x, neighbor_y

    def cells(self) -> Iterator[tuple[int, int]]:
        """Yield every cell coordinate in row-major order."""
        for y in range(self.height):
            for x in range(self.width):
                yield x, y

    def get_all_cells(self) -> list[tuple[int, int, Cell]]:
        """Return all maze cells with their coordinates ``(x, y, cell)``.

        TODO: comprobar si se usa; si no, eliminar (``cells()`` cubre
        el recorrido).
        """
        return [(x, y, self.grid[y][x]) for x, y in self.cells()]

    def non_pattern_cells(self) -> list[tuple[int, int]]:
        """Return every walkable coordinate, excluding the ``42`` cells."""
        return [
            (x, y)
            for x, y in self.cells()
            if (x, y) not in self.pattern42_cells
        ]

    # -- Paredes -------------------------------------------------------------
    def open_wall(
        self,
        x: int,
        y: int,
        direction: Direction,
    ) -> bool:
        """Open a wall and the matching wall of the neighbouring cell.

        Modifica las dos celdas a la vez (A.EAST = 0 y B.WEST = 0), lo que
        garantiza la coherencia exigida por el enunciado: cada pared
        compartida está codificada igual en ambas celdas.

        Las celdas del patrón ``42`` nunca se abren. Si se intenta abrir
        hacia fuera (por ejemplo ``(0, 0)`` hacia WEST) no hay vecino, se
        devuelve ``False`` y el borde exterior permanece cerrado.

        Returns:
            ``True`` if a valid passage was opened, otherwise ``False``.

        Raises:
            IndexError: If the source coordinates are outside the maze.
        """
        self.get_cell(x, y)
        neighbor = self.get_neighbor(x, y, direction)
        if neighbor is None:
            return False
        if (x, y) in self.pattern42_cells:
            return False
        if neighbor in self.pattern42_cells:
            return False
        neighbor_x, neighbor_y = neighbor
        self.get_cell(x, y).remove_wall(direction)
        self.get_cell(neighbor_x, neighbor_y).remove_wall(
            direction.opposite
        )
        return True

    def close_wall(
        self,
        x: int,
        y: int,
        direction: Direction,
    ) -> bool:
        """Close a wall and the matching wall of the neighbouring cell.

        Returns:
            ``True`` if a valid wall was closed, otherwise ``False``.

        Raises:
            IndexError: If the source coordinates are outside the maze.
        """
        cell = self.get_cell(x, y)
        neighbor = self.get_neighbor(x, y, direction)
        if neighbor is None:
            return False
        neighbor_x, neighbor_y = neighbor
        cell.add_wall(direction)
        self.get_cell(neighbor_x, neighbor_y).add_wall(
            direction.opposite
        )
        return True

    def has_wall(
        self,
        x: int,
        y: int,
        direction: Direction,
    ) -> bool:
        """Return whether the cell at ``(x, y)`` has that wall closed."""
        return self.get_cell(x, y).has_wall(direction)

    def mark_visited(self, x: int, y: int) -> None:
        """Mark the cell at ``(x, y)`` as visited."""
        self.get_cell(x, y).visited = True

    def reset_visited(self) -> None:
        """Clear the visited flag of every cell."""
        for row in self.grid:
            for cell in row:
                cell.visited = False

    # -- Salida a fichero ----------------------------------------------------
    def to_hex_grid(self) -> list[str]:
        """Return the maze using one hexadecimal digit per cell."""
        return [
            "".join(cell.to_hex() for cell in row) for row in self.grid
        ]

    def build_output(self) -> str:
        """Build the exact content of the output file.

        Formato: una fila hexadecimal por cada fila del laberinto, una
        línea vacía, la entrada, la salida y el camino más corto.
        """
        entry_x, entry_y = self.entry
        exit_x, exit_y = self.exit
        lines = [
            *self.to_hex_grid(),
            "",
            f"{entry_x},{entry_y}",
            f"{exit_x},{exit_y}",
            self.shortest_path,
        ]
        return "\n".join(lines) + "\n"

    def write_maze(self, path: str | Path | None = None) -> Path:
        """Write the maze to disk and return the final path.

        Crea el directorio padre si no existe y usa ``\\n`` como fin de
        línea en todas las plataformas.

        Args:
            path: Ruta de destino. Por defecto ``self.output_file``.

        Raises:
            MazeError: Si no hay ninguna ruta disponible.
        """
        target = path if path is not None else self.output_file
        if target is None:
            raise MazeError("No hay ruta de salida configurada.")
        output = Path(target)
        output.parent.mkdir(parents=True, exist_ok=True)
        content = self.build_output()
        with output.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
        return output

    # -- Stubs de la app (pendientes) ---------------------------------------
    def display_maze(self) -> None:
        """Muestra el laberinto según ``self.theme.renderer_type``.

        TODO: es presentación; lo ideal es moverlo a un renderer.
        """
        raise NotImplementedError

    def regenerate_maze(self) -> None:
        """Regenera el laberinto según el algoritmo de la configuración.

        TODO: la regeneración necesita un generador; lo ideal es que la
        orqueste un controlador (ver ``MazeGenerator``).
        """
        raise NotImplementedError

    # -- Análisis ------------------------------------------------------------
    def _is_open_block(self, left: int, top: int) -> bool:
        """Return whether the 3x3 block at ``(left, top)`` is fully open."""
        for y in range(top, top + 3):
            for x in range(left, left + 3):
                cell = self.get_cell(x, y)
                if x < left + 2 and cell.has_wall(Direction.EAST):
                    return False
                if y < top + 2 and cell.has_wall(Direction.SOUTH):
                    return False
        return True

    def has_open_3x3(self) -> bool:
        """Return whether the maze contains a fully open ``3x3`` area."""
        for top in range(self.height - 2):
            for left in range(self.width - 2):
                if self._is_open_block(left, top):
                    return True
        return False

    def open_neighbors(self, x: int, y: int) -> list[tuple[int, int]]:
        """Return neighbours reachable through open passages."""
        if (x, y) in self.pattern42_cells:
            return []
        result: list[tuple[int, int]] = []
        for direction in CARDINAL_DIRECTIONS:
            neighbor = self.get_neighbor(x, y, direction)
            if neighbor is None or neighbor in self.pattern42_cells:
                continue
            neighbor_x, neighbor_y = neighbor
            if self.has_wall(x, y, direction):
                continue
            if self.has_wall(neighbor_x, neighbor_y, direction.opposite):
                continue
            result.append(neighbor)
        return result

    def region(
        self, start: tuple[int, int] | None = None
    ) -> set[tuple[int, int]]:
        """Return every cell connected to ``start`` through passages."""
        origin = self.entry if start is None else start
        self.get_cell(*origin)
        seen: set[tuple[int, int]] = {origin}
        pending: list[tuple[int, int]] = [origin]
        while pending:
            current = pending.pop()
            for neighbor in self.open_neighbors(*current):
                if neighbor not in seen:
                    seen.add(neighbor)
                    pending.append(neighbor)
        return seen

    def is_fully_connected(self) -> bool:
        """Return whether every non-``42`` cell belongs to one region."""
        target = set(self.non_pattern_cells())
        if not target:
            return True
        return self.region(self.entry) == target

    def count_passages(self) -> int:
        """Return the number of open passages between adjacent cells."""
        total = 0
        for x, y in self.non_pattern_cells():
            for direction in (Direction.EAST, Direction.SOUTH):
                neighbor = self.get_neighbor(x, y, direction)
                if neighbor is None:
                    continue
                if neighbor in self.pattern42_cells:
                    continue
                neighbor_x, neighbor_y = neighbor
                if self.has_wall(x, y, direction):
                    continue
                if self.has_wall(
                    neighbor_x, neighbor_y, direction.opposite
                ):
                    continue
                total += 1
        return total

    def count_loops(self) -> int:
        """Return the number of independent cycles in the walkable graph."""
        cells = self.non_pattern_cells()
        if not cells:
            return 0
        remaining = set(cells)
        components = 0
        while remaining:
            start = remaining.pop()
            component = self.region(start)
            remaining.difference_update(component)
            components += 1
        return self.count_passages() - len(cells) + components

    def dead_end_cells(self) -> list[tuple[int, int]]:
        """Return walkable cells with exactly one open passage.

        This includes cells enclosed by the ``42`` pattern. Use
        :meth:`real_dead_end_cells` to count only the ones that could
        still be connected to another normal cell.
        """
        return [
            (x, y)
            for x, y in self.non_pattern_cells()
            if len(self.open_neighbors(x, y)) == 1
        ]

    def _has_openable_wall(self, x: int, y: int) -> bool:
        for direction in CARDINAL_DIRECTIONS:
            neighbor = self.get_neighbor(x, y, direction)
            if neighbor is None:
                continue
            if neighbor in self.pattern42_cells:
                continue
            if self.has_wall(x, y, direction):
                return True
        return False

    def real_dead_end_cells(self) -> list[tuple[int, int]]:
        """Return dead ends with at least one wall openable to a cell."""
        return [
            (x, y)
            for x, y in self.dead_end_cells()
            if self._has_openable_wall(x, y)
        ]

    def enclosed_dead_end_cells(self) -> list[tuple[int, int]]:
        """Return dead ends surrounded only by the border or ``42`` cells."""
        real = set(self.real_dead_end_cells())
        return [
            cell for cell in self.dead_end_cells() if cell not in real
        ]