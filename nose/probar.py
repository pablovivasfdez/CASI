from te import MAZE_THEMES, MazeRendererEnum, ColorType
from core import Maze, Direction, STEP
from controllers.MazeController import MazeController
from ac import MazeConfig


def pixel(color: int) -> str:
    """Un 'píxel': dos espacios con fondo de color y reset al final."""
    return f"\x1b[48;5;{color}m  \x1b[0m"


def ejercicio_3(maze: list[list[ColorType]], w: int, h: int, theme_name: str):
    palette = MAZE_THEMES[theme_name].get_palette(MazeRendererEnum.TERMINAL)
    for i in range(h):
        for j in range(w):
            print(pixel(palette.get(maze[i][j])), end="")
        print()


def paint_path(
    canvas: list[list[ColorType]], maze: Maze, path: str
) -> None:
    """Pinta el camino más corto sobre el lienzo."""
    x, y = maze.entry
    for letter in path:
        dx, dy = STEP[letter]
        canvas[2 * y + 1 + dy][2 * x + 1 + dx] = ColorType.PATH
        x, y = x + dx, y + dy
        if (x, y) not in (maze.entry, maze.exit):
            canvas[2 * y + 1][2 * x + 1] = ColorType.PATH


def build_canvas(maze: Maze, path: str | None) -> list[list[ColorType]]:
    """Convierte el laberinto en una matriz de colores."""
    cols = 2 * maze.width + 1
    rows = 2 * maze.height + 1
    canvas = [[ColorType.WALL] * cols for _ in range(rows)]
    for y in range(maze.height):
        for x in range(maze.width):
            cr, cc = 2 * y + 1, 2 * x + 1      # fila y columna en el lienzo
            if ((x, y) in maze.pattern42_cells):
                canvas[cr][cc] = ColorType.SEED
            elif ((x, y) == maze.entry):
                canvas[cr][cc] = ColorType.START
            elif((x, y) == maze.exit):
                canvas[cr][cc] = ColorType.END
            else:
                canvas[cr][cc] = ColorType.FLOOR
            if not maze.has_wall(x, y, Direction.NORTH):
                canvas[cr - 1][cc] = ColorType.FLOOR
            if not maze.has_wall(x, y, Direction.SOUTH):
                canvas[cr + 1][cc] = ColorType.FLOOR
            if not maze.has_wall(x, y, Direction.EAST):
                canvas[cr][cc + 1] = ColorType.FLOOR
            if not maze.has_wall(x, y, Direction.WEST):
                canvas[cr][cc - 1] = ColorType.FLOOR
    if path is not None:
        paint_path(canvas, maze, path)
    return canvas

if __name__ == "__main__":
    config = MazeConfig.from_file("ac/con.txt")
    m = MazeController(config)
    path = m.get_shortest_path()
    max = m.get_model()


    canvas = build_canvas(max, path)
    ejercicio_3(canvas, 2 * max.width + 1, 2 * max.height + 1, "midnight")
