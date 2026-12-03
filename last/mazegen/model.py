"""Core data structures for the reusable ``mazegen`` package.

The module is intentionally self-contained.  It only depends on the
Python standard library and never imports modules from the application
that consumes the package.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntFlag
from typing import Iterable, Iterator

ALL_WALLS: int = 0xF


class MazeError(Exception):
    """Raised when a maze cannot be built, generated or solved."""


class Direction(IntFlag):
    """Cardinal directions and their wall bits.

    The integer value is the bit used by the hexadecimal wall encoding:
    North is the least significant bit and West the most significant one.
    """

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8

    @property
    def delta(self) -> tuple[int, int]:
        """Return the ``(dx, dy)`` offset for this direction."""
        if self == Direction.NORTH:
            return (0, -1)
        if self == Direction.EAST:
            return (1, 0)
        if self == Direction.SOUTH:
            return (0, 1)
        if self == Direction.WEST:
            return (-1, 0)
        raise MazeError(f"Dirección no válida: {self!r}")

    @property
    def opposite(self) -> Direction:
        """Return the direction seen from the neighbouring cell."""
        if self == Direction.NORTH:
            return Direction.SOUTH
        if self == Direction.EAST:
            return Direction.WEST
        if self == Direction.SOUTH:
            return Direction.NORTH
        if self == Direction.WEST:
            return Direction.EAST
        raise MazeError(f"Dirección no válida: {self!r}")


CARDINAL_DIRECTIONS: tuple[Direction, ...] = (
    Direction.NORTH,
    Direction.EAST,
    Direction.SOUTH,
    Direction.WEST,
)


@dataclass
class Cell:
    """A single maze cell.

    Attributes:
        walls: Bit mask where a set bit means a closed wall.
        visited: Generic visit marker available to package users.
    """

    walls: int = ALL_WALLS
    visited: bool = False

    def has_wall(self, direction: Direction) -> bool:
        """Return whether the wall in ``direction`` is closed."""
        return bool(self.walls & int(direction))

    def add_wall(self, direction: Direction) -> None:
        """Close the wall in ``direction``."""
        self.walls |= int(direction)

    def remove_wall(self, direction: Direction) -> None:
        """Open the wall in ``direction``."""
        self.walls &= ~int(direction)

    def is_fully_closed(self) -> bool:
        """Return whether the four walls are closed."""
        return self.walls == ALL_WALLS

    def to_hex(self) -> str:
        """Return the wall mask as one uppercase hexadecimal digit."""
        return format(self.walls, "X")


class Maze:
    """Rectangular maze grid with coherent walls on both sides.

    Args:
        width: Number of cells in the horizontal axis.
        height: Number of cells in the vertical axis.
        entry: Entry coordinates as ``(x, y)``.
        exit: Exit coordinates as ``(x, y)``.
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
        #protege el logo entrada y salida
        self._validate_layout()
        for position in self.pattern42_cells:
            self.get_cell(*position).walls = ALL_WALLS

    "se?"
    @property
    def pattern42(self) -> set[tuple[int, int]]:
        """Alias for :attr:`pattern42_cells`."""
        return self.pattern42_cells

    "se"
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

#OJOJOJO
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

    def open_wall(
        self,
        x: int,
        y: int,
        direction: Direction,
    ) -> bool:
        """Open a wall and the matching wall of the neighbouring cell.

        Cells that belong to the ``42`` pattern can never be opened.

        Returns:
            ``True`` if a valid passage was opened, otherwise ``False``.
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

#OJOJOJOJO
    def non_pattern_cells(self) -> list[tuple[int, int]]:
        """Return every walkable coordinate, excluding the ``42`` cells."""
        return [
            (x, y)
            for x, y in self.cells()
            if (x, y) not in self.pattern42_cells
        ]

#   APARTIIR D EAQUI MRIAR SI TIENEN USO O NO
    def cells(self) -> Iterator[tuple[int, int]]:
        """Yield every cell coordinate in row-major order."""
        for y in range(self.height):
            for x in range(self.width):
                yield x, y