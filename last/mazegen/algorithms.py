from __future__ import annotations
import random
from collections import deque
from .model import CARDINAL_DIRECTIONS, Direction, Maze, MazeError

WallCandidate = tuple[int, int, Direction]
Neighbor = tuple[Direction, tuple[int, int]]
SUPPORTED_ALGORITHMS: tuple[str, ...] = ("dfs", "hunt_and_kill")
Parent = tuple[tuple[int, int], str] | None
Position = tuple[int, int]
Edge = frozenset  # frozenset({celda_a, celda_b}): arista sin dirección
LETTERS: dict[Direction, str] = {
    Direction.NORTH: "N",
    Direction.EAST: "E",
    Direction.SOUTH: "S",
    Direction.WEST: "W",
}
DELTAS = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}


class BaseAlgorithm:
    """Base class: shared tools (braid, BFS solver, bridge detection).
    Subclasses only need to implement `_carve`, which generates the
    initial (perfect) maze.
    """
    def __init__(
        self,
        maze: Maze,
        rng: random.Random,
        start: tuple[int, int] | None = None,
        finish: tuple[int, int] | None = None,
    ) -> None:
        self.maze = maze
        self.rng = rng
        self.start = start
        self.visited: set[tuple[int, int]] = set()
        self.finish = finish

    def generate(self) -> None:
        """Main method that launches the algorithm (Facade)."""
        self._carve()

    def _carve(self) -> None:
        """Generate the maze. Must be implemented by each subclass."""
        raise NotImplementedError

    # ------------------------------------------------------------------
    # Comprobación de bloques 3x3 abiertos
    # ------------------------------------------------------------------
    def _search_square(self, x: int, y: int) -> bool:
        """Check the 2x2 group of cells whose top-left cell is (x, y).

        Returns True if at least one of those cells still has an EAST or
        SOUTH wall (i.e. the area is NOT fully open). Returns False if
        all the inner walls of the group are open.
        """
        for c in range(y, y + 2):
            for l in range(x, x + 2):
                cell = self.maze.get_cell(l, c)
                if cell.has_wall(Direction.EAST) or cell.has_wall(Direction.SOUTH):
                    return True
        return False

    def _makes_3_square(self, x: int, y: int, direction: Direction) -> bool:
        """Return True if opening the wall at (x, y) towards `direction`
        would create a fully open 3x3 area.

        The wall is opened temporarily, only the windows that could be
        affected are checked, and the wall is closed again.
        """
        neighbor = self.maze.get_neighbor(x, y, direction)
        if neighbor is None:
            return False
        nx, ny = neighbor

        if not self.maze.open_wall(x, y, direction):
            return False

        min_x = max(0, min(x, nx) - 2)
        min_y = max(0, min(y, ny) - 2)
        max_x = min(self.maze.width - 3, max(x, nx))
        max_y = min(self.maze.height - 3, max(y, ny))

        creates = False
        for sy in range(min_y, max_y + 1):
            for sx in range(min_x, max_x + 1):
                if not self._search_square(sx, sy):
                    creates = True
                    break
            if creates:
                break

        self.maze.close_wall(x, y, direction)
        return creates

    # ------------------------------------------------------------------
    # Braid: aleatorio + garantía de dos caminos entre entrada y salida
    # ------------------------------------------------------------------
    def braid(self, p_break: float = 0.45) -> bool:
        """Randomly break walls (probability p_break per cell), remove
        dead ends, and then guarantee that there are at least two
        independent paths between the entry and the exit.

        Returns:
            True if two independent paths exist, False if it was not
            possible (maze too small / 3x3 restriction).
        """
        for cy in range(self.maze.height):
            for cx in range(self.maze.width):
                if (cx, cy) in self.maze.pattern42_cells:
                    continue

                if self.rng.random() < p_break:
                    directions = list(CARDINAL_DIRECTIONS)
                    direction = self.rng.choice(directions)
                    neighbor = self.maze.get_neighbor(cx, cy, direction)

                    if neighbor is None or neighbor in self.maze.pattern42_cells:
                        continue

                    if self.maze.has_wall(cx, cy, direction) and not self._makes_3_square(cx, cy, direction):
                        self.maze.open_wall(cx, cy, direction)
        self.remove_dead_ends()
        return self._ensure_two_paths()


    def _degree(self, x: int, y: int) -> int:
        """Number of open passages leaving cell (x, y).

        A neighbor counts only if it exists (not the border) and there
        is no wall between both cells. Degree 1 means a dead end.
        """
        return sum(
            1 
            for d in CARDINAL_DIRECTIONS 
            if self.maze.get_neighbor(x, y, d) is not None
            and not self.maze.has_wall(x, y, d)
        )


    def remove_dead_ends(self) -> None:
        """Open one wall in every dead end (single pass).

        For each dead end, the candidate walls are those that exist, do
        not lead to the logo and do not create a 3x3 block. Walls that
        lead to another dead end are preferred, since that fixes two
        dead ends at once. If there is no valid candidate, the dead end
        stays (a couple of them are tolerated).
        """
        dead = []
        for y in range(self.maze.height):
            for x in range(self.maze.width):
                if (x, y) not in self.maze.pattern42_cells and self._degree(x, y) == 1:
                    dead.append((x, y))
        self.rng.shuffle(dead)
        for x, y in dead:
            if self._degree(x, y) != 1:
                continue
            options = []
            for d in CARDINAL_DIRECTIONS:
                n = self.maze.get_neighbor(x, y, d)
                if n is None or n in self.maze.pattern42_cells:
                    continue
                if not self.maze.has_wall(x, y, d):
                    continue
                if self._makes_3_square(x, y, d):
                    continue
                options.append((self._degree(*n) != 1,d))
            if options:
                options.sort(key=lambda o: o[0])
                self.maze.open_wall(x, y, options[0][1])


    def _endpoints(self) -> tuple[Position, Position]:
        """Return (origin, destination) of the search.

        Uses `start`/`finish` if given, otherwise the maze entry/exit.
        """
        origin = self.maze.entry if self.start is None else self.start
        destination = self.maze.exit if self.finish is None else self.finish
        return origin, destination


    def solve(self, blocked: set[Edge] | None = None) -> str:
        """Shortest path from origin to destination using BFS.

        Args:
            blocked: optional set of edges that cannot be crossed.

        Returns:
            The path as a string of letters (e.g. "SSEENE").

        Raises:
            MazeError: if there is no path between origin and destination.
        """
        origin = self.maze.entry if self.start is None else self.start
        destination = self.maze.exit if self.finish is None else self.finish

        parents: dict[Position, Parent] = {origin: None}
        queue: deque[Position] = deque([origin])
        while queue:
            current = queue.popleft()
            if current == destination:
                break
            for direction in CARDINAL_DIRECTIONS:
                neighbor = self.maze.get_neighbor(
                    current[0],
                    current[1],
                    direction
                )
                if neighbor is None: continue
                if neighbor in self.maze.pattern42_cells: continue
                if neighbor in parents: continue
                if self.maze.has_wall(current[0], current[1], direction): continue
                if blocked and frozenset((current, neighbor)) in blocked: continue
                parents[neighbor] = (current, LETTERS[direction])
                queue.append(neighbor)

        if destination not in parents:
            raise MazeError(
                "There is no existing path between the start and the exit"
            )

        steps: list[str] = []
        node = destination
        while node != origin:
            parent = parents[node]
            if parent is None:
                raise MazeError(
                    "It was impossible to rebuild the shortests path"
                )
            previous, letter = parent
            steps.append(letter)
            node = previous
        steps.reverse()
        return "".join(steps)


    def _open_neighbors(self, pos: Position) -> list[Position]:
        """Return the neighbors reachable from `pos`: inside the maze,
        outside the logo and with no wall in between (adjacency list)."""
        x, y = pos
        result: list[Position] = []
        for d in CARDINAL_DIRECTIONS:
            n = self.maze.get_neighbor(x, y, d)
            if (
                n is not None
                and n not in self.maze.pattern42_cells
                and not self.maze.has_wall(x, y, d)
            ):
                result.append(n)
        return result


    def _all_bridges(self) -> set[Edge]:
        """Find all the bridges of the maze with Tarjan's algorithm, similar to
        double ticket.

        A bridge is an edge (open passage) whose removal disconnects the
        graph. Two numbers are stored per cell during an iterative DFS:
          - disc: discovery order (fixed once assigned).
          - low: lowest `disc` reachable from the cell or its subtree
            using at most one back edge (a loop). It is updated while
            exploring.
        The edge parent -> child is a bridge if low[child] > disc[parent].

        Only the cells reachable from the origin are explored.
        """
        origin, _ = self._endpoints()
        disc: dict[Position, int] = {origin: 0}
        low: dict[Position, int] = {origin: 0}
        bridges: set[Edge] = set()
        counter = 0
        stack = [(origin, None, iter(self._open_neighbors(origin)))]
        while stack:
            node, parent, it = stack[-1]
            advanced = False
            for nb in it:
                if nb == parent:
                    continue
                if nb in disc:
                    low[node] = min(low[node], disc[nb])
                else:
                    counter += 1
                    disc[nb] = low[nb] = counter
                    stack.append((nb, node, iter(self._open_neighbors(nb))))
                    advanced = True
                    break
            if not advanced:
                stack.pop()
                if parent is not None:
                    low[parent] = min(low[parent], low[node])
                    if low[node] > disc[parent]:
                        bridges.add(frozenset((parent, node)))
        return bridges


    def _bridges_on_path(self) -> list[Edge] | None:
        """Return the bridges that lie on the shortest path origin ->
        destination, or None if they are not connected.

        If the list is empty, there are at least two edge-independent
        paths between them.
        """
        try:
            steps = self.solve()
        except MazeError:
            return None          # E y X no están conectados

        all_bridges = self._all_bridges()
        current, _ = self._endpoints()
        result: list[Edge] = []
        for letter in steps:
            dx, dy = DELTAS[letter]
            nxt = (current[0] + dx, current[1] + dy)
            edge = frozenset((current, nxt))
            if edge in all_bridges:
                result.append(edge)
            current = nxt
        return result

    def _ensure_two_paths(self) -> bool:
        """Try to get two independent paths between origin and destination.

        Tries to open walls (in random order) and keeps only those that
        reduce the number of bridges on the shortest path. Stops when no
        bridges are left.

        Returns:
            True if there are no bridges left, False otherwise.
        """
        bridges = self._bridges_on_path()
        if bridges is None:
            return False
        if not bridges:
            return True

        candidates: list[WallCandidate] = []
        for cy in range(self.maze.height):
            for cx in range(self.maze.width):
                if (cx, cy) in self.maze.pattern42_cells:
                    continue
                for direction in (Direction.EAST, Direction.SOUTH):
                    neighbor = self.maze.get_neighbor(cx, cy, direction)
                    if (
                        neighbor is not None
                        and neighbor not in self.maze.pattern42_cells
                        and self.maze.has_wall(cx, cy, direction)
                    ):
                        candidates.append((cx, cy, direction))
        self.rng.shuffle(candidates)

        for cx, cy, direction in candidates:
            if self._makes_3_square(cx, cy, direction):
                continue                      # otro muro lo hizo inseguro
            self.maze.open_wall(cx, cy, direction)
            new_bridges = self._bridges_on_path()
            if new_bridges is not None and len(new_bridges) < len(bridges):
                bridges = new_bridges
                if not bridges:
                    return True
            else:
                self.maze.close_wall(cx, cy, direction)
        return not bridges

    def _resolve_start(self) -> tuple[int, int]:
        """Return a valid starting cell for the generation.

        Uses `start` (or the maze entry) if it is inside the maze and not
        part of the logo. Otherwise, uses the first free cell.
        """
        candidate = self.maze.entry if self.start is None else self.start
        if (
            self.maze.is_inside(*candidate)
            and candidate not in self.maze.pattern42_cells
        ):
            return candidate
        cells = self.maze.non_pattern_cells()
        if not cells:
            raise MazeError("No hay celdas libres para generar el laberinto.")
        return cells[0]


class DFS(BaseAlgorithm):
    def _carve(self) -> None:
        """Maze generation with iterative randomized depth-first search."""
        current = self._resolve_start()
        self.visited = {current}
        stack: list[tuple[int, int]] = [current]

        while stack:
            x, y = stack[-1]
            directions = list(CARDINAL_DIRECTIONS)
            self.rng.shuffle(directions)

            moved = False
            for direction in directions:
                neighbor = self.maze.get_neighbor(x, y, direction)

                if neighbor is None or neighbor in self.maze.pattern42_cells:
                    continue

                if neighbor in self.visited:
                    continue

                self.maze.open_wall(x, y, direction)
                self.visited.add(neighbor)
                stack.append(neighbor)
                moved = True
                break

            if not moved:
                stack.pop()


class HuntAndKill(BaseAlgorithm):
    """Maze generation with the hunt-and-kill algorithm."""

    def _unvisited_neighbors(self, position: tuple[int, int]) -> list[Neighbor]:
        """Neighbors of `position` that are not visited yet (and are not
        part of the logo)."""
        x, y = position
        result: list[Neighbor] = []
        for direction in CARDINAL_DIRECTIONS:
            neighbor = self.maze.get_neighbor(x, y, direction)
            if neighbor is None:
                continue
            if neighbor in self.maze.pattern42_cells:
                continue
            if neighbor in self.visited:
                continue
            result.append((direction, neighbor))
        return result

    def _visited_neighbors(self, position: tuple[int, int]) -> list[Neighbor]:
        """Neighbors of `position` that are already visited (and are not
        part of the logo)."""
        x, y = position
        result: list[Neighbor] = []
        for direction in CARDINAL_DIRECTIONS:
            neighbor = self.maze.get_neighbor(x, y, direction)
            if neighbor is None:
                continue
            if neighbor in self.maze.pattern42_cells:
                continue
            if neighbor in self.visited:
                result.append((direction, neighbor))
        return result

    def _hunt(self) -> tuple[int, int] | None:
        """Hunt phase: scan the maze row by row looking for an unvisited
        cell that has a visited neighbor. Connect it to one of them and
        return it as the new current cell. Returns None if there are no
        cells left (generation finished)."""
        for y in range(self.maze.height):
            for x in range(self.maze.width):
                position = (x, y)
                if position in self.visited:
                    continue
                if position in self.maze.pattern42_cells:
                    continue
                candidates = self._visited_neighbors(position)
                if not candidates:
                    continue
                direction, _ = self.rng.choice(candidates)
                self.maze.open_wall(x, y, direction)
                self.visited.add(position)
                return position
        return None

    def _carve(self) -> None:
        """Carve a perfect maze with the hunt-and-kill algorithm."""
        current = self._resolve_start()
        self.visited = {current}
        while True:
            candidates = self._unvisited_neighbors(current)
            if candidates:
                direction, neighbor = self.rng.choice(candidates)
                self.maze.open_wall(current[0], current[1], direction)
                self.visited.add(neighbor)
                current = neighbor
                continue
            hunted = self._hunt()
            if hunted is None:
                return
            current = hunted


class BFS(BaseAlgorithm):
    """Used only as a solver: `solve()` is inherited from BaseAlgorithm."""
 
    def _carve(self) -> None:
        ...


class AlgorithmFactory:
    @classmethod
    def get_algorithm(
        cls,
        maze: Maze,
        algorithm: str,
        rng: random.Random,
        start: tuple[int, int] | None,
        finish: tuple[int, int] | None = None,
    ) -> BaseAlgorithm:
        """Factory that builds the algorithm requested by name."""
        if algorithm == "dfs":
            return DFS(maze, rng, start, finish)
        if algorithm == "hunt_and_kill":
            return HuntAndKill(maze, rng, start, finish)
        raise MazeError(
            f"Unknown algorithm: {algorithm!r}. "
            f"Try with: {', '.join(SUPPORTED_ALGORITHMS)}."
        )