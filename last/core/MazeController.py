from __future__ import annotations
from pathlib import Path

from mazegen import MazeGenerator
from mazegen.model import Maze as MazeModel, MazeError  # MazeError por si lo capturas fuera
from config import MazeConfig
from themes import MAZE_THEMES, MazeTheme


class Maze:
    """App-level maze: config + theme + generator + output."""

    def __init__(self, maze_conf: MazeConfig) -> None:
        self._maze_config: MazeConfig = maze_conf
        #quitar theme
        self._theme: MazeTheme = MAZE_THEMES[maze_conf.maze_theme]
        self.regenerations = 0
        self._generate()

    def _generate(self) -> None:
        self._generator: MazeGenerator = self._build_generator(self._current_seed())
        self.model: MazeModel = self._generator.generate()
        self.shortest_path: str = self._generator.solve()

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

    @property
    def warning(self) -> str | None:
        return self._generator.last_warning

    def regenerate_maze(self) -> None:
        # nueva seed para que salga un laberinto distinto, igual tiene que devolver un string que es la solucion
        self.regenerations += 1
        self._generate()

    def get_maze_config(self) -> MazeConfig: return self._maze_config
    def set_maze_config(self, c: MazeConfig) -> None: self._maze_config = c
    def get_maze_theme(self) -> MazeTheme: return self._theme
    def set_maze_theme(self, t: MazeTheme) -> None: self._theme = t

    def _current_seed(self) -> int | None:
        """Calcula la semilla de la siguiente generación."""
        if self._maze_config.maze_seed is None:
            return None
        return self._maze_config.maze_seed + self.regenerations

    def to_hex_grid(self) -> list[str]:
        return ["".join(c.to_hex() for c in row) for row in self.model.grid]

    def build_output(self) -> str:
        ex, ey = self.model.entry
        xx, xy = self.model.exit
        lines = [*self.to_hex_grid(), "", f"{ex},{ey}", f"{xx},{xy}",
                 self.shortest_path]
        return "\n".join(lines) + "\n"

    def write_maze(self) -> Path:
        path = Path(self._maze_config.output_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="\n") as f:
            f.write(self.build_output())
        return path

    def display_maze(self) -> None:
        ...  # renderer según self._theme.renderer_type, leyendo self.model


    """
    set_entry(x, y) y set_exit(x, y)
    """
    
    """
    def change_algorithm(self) -> None:
    index = ALGORITHMS.index(self._algorithm)
    self._algorithm = ALGORITHMS[(index + 1) % len(ALGORITHMS)]
    self.regenerate_maze()
    """

    """def load_configuration(path: str | Path) -> MazeConfig:
    Carga la configuración desde ``path``.
    return MazeConfig.from_file(path)
    """
