from __future__ import annotations
from pathlib import Path

from mazegen import MazeGenerator
from core import Maze as MazeModel, MazeError  # por si lo capturas fuera
from ac import MazeConfig #volver a normal
from typing import Any


class MazeController:
    """App-level maze: config + theme + generator + output."""

    def __init__(self, maze_conf: MazeConfig) -> None:
        self._maze_config: MazeConfig = maze_conf
        self.regenerations = 0
        self._generate()
        self.write_maze()

    def _generate(self) -> None:
        generator = self._build_generator(self._current_seed())
        model = generator.generate()
        path = generator.solve()
        self._generator: MazeGenerator = generator
        self._model: MazeModel = model
        self._shortest_path: str = path

    def _build_generator(self, seed: int | None) -> MazeGenerator:
        cfg = self._maze_config
        return MazeGenerator(
            width=cfg.maze_width,
            height=cfg.maze_height,
            entry=cfg.maze_entry,
            exit=cfg.maze_exit,
            perfect=cfg.perfect,
            seed=seed,
            algorithm=cfg.maze_algorithm_gen,
        )
    #Aqui habria que meter el solver tmb pero si tuvieramos 2 diferentes, sino tira de BFS

    def get_warnings(self) -> str | None:
        return self._generator.last_warning

    def regenerate_maze(self) -> None:
        # nueva seed para que salga un laberinto distinto, igual tiene que devolver un string que es la solucion
        self.regenerations += 1
        try:
            self._generate()
        except (MazeError, ValueError):
            self.regenerations -= 1
            raise
        self.write_maze()

    def get_model(self) -> MazeModel: return self._model
    def get_shortest_path(self) -> str: return self._shortest_path


    def _current_seed(self) -> int | None:
        """Calcula la semilla de la siguiente generación."""
        if self._maze_config.maze_seed is None:
            return None
        return self._maze_config.maze_seed + self.regenerations

    def _to_hex_grid(self) -> list[str]:
        return ["".join(c.to_hex() for c in row) for row in self._model.grid]

    def _build_output(self) -> str:
        """Build the exact content of the output file.

        Formato: una fila hexadecimal por cada fila del laberinto, una
        línea vacía, la entrada, la salida y el camino más corto.
        """
        ex, ey = self._model.entry
        xx, xy = self._model.exit
        lines = [*self._to_hex_grid(), "", f"{ex},{ey}", f"{xx},{xy}",
                 self._shortest_path]
        return "\n".join(lines) + "\n"

    def write_maze(self) -> Path:
        """Write the maze to disk and return the final path.

        Crea el directorio padre si no existe y usa ``\\n`` como fin de
        línea en todas las plataformas.

        Returns:
            Ruta del fichero escrito (``output_file`` de la config).

        Raises:
            OSError: Si no se puede crear o escribir el fichero.
        """
        path = Path(self._maze_config.output_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="\n") as f:
            f.write(self._build_output())
        return path

    def on_config_changed(self, maze_config: MazeConfig) -> None:
        previous = (self._maze_config, self.regenerations)
        self._maze_config = maze_config
        self.regenerations = 0
        try:
            self._generate()
        except (MazeError, ValueError):
            self._maze_config, self.regenerations = previous
            raise
        self.write_maze()
