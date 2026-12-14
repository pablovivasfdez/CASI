"""Modelo unificado del laberinto: mazegen (model) + clase Maze de la app.

Reúne en un solo fichero:
    - Errores, direcciones y celdas (antes en ``mazegen/model.py``).
    - La rejilla ``Maze`` con paredes coherentes y protección del patrón 42.


"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntFlag
from typing import Iterable, Iterator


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

    Raises:
        MazeError: If the dimensions, entry, exit or pattern are invalid.

    """

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int] | None = None,
        exit: tuple[int, int] | None = None,
        pattern42_cells: Iterable[tuple[int, int]] | None = None,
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

        # Valida entrada/salida/patrón y cierra por completo el logo 42.
        self._validate_layout()
        for position in self.pattern42_cells:
            self.get_cell(*position).walls = ALL_WALLS

    # -- Validación y patrón 42 ---------------------------------------------
    @property
    def maze_pattern(self) -> set[tuple[int, int]]:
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

