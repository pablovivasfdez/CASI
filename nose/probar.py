from te import MAZE_THEMES, MazeRendererEnum, ColorType
from core import Maze, Direction
from controllers.MazeController import MazeController
from ac import MazeConfig


def pixel(color: int) -> str:
    """Un 'píxel': dos espacios con fondo de color y reset al final."""
    return f"\x1b[48;5;{color}m  \x1b[0m"


def ejercicio_1() -> None:
    print("Colores básicos (0 a 15):")
    print("".join(pixel(i) for i in range(16)))
    print()
    print("201 y 46 juntos:")
    print(pixel(201) + pixel(46))
    print()


def ejercicio_2(theme_name: str) -> None:
    palette = MAZE_THEMES[theme_name].get_palette(MazeRendererEnum.TERMINAL)
    print(f"Tema: {theme_name}")
    for color_type in ColorType:
        color = palette.get(color_type)
        print(f"  {color_type.value:<11} {color:>3} {pixel(color)}")
    print()


def ejercicio_3(maze: list[list[ColorType]], w: int, h: int, theme_name: str):
    palette = MAZE_THEMES[theme_name].get_palette(MazeRendererEnum.TERMINAL)
    for i in range(h):
        for j in range(w):
            print(pixel(palette.get(maze[i][j])), end="")
        print()


def build_canvas(maze: Maze) -> list[list[ColorType]]:
    """Convierte el laberinto en una matriz de colores."""
    cols = 2 * maze.width + 1
    rows = 2 * maze.height + 1
    canvas = [[ColorType.WALL] * cols for _ in range(rows)]
    for y in range(maze.height):
        for x in range(maze.width):
            cr, cc = 2 * y + 1, 2 * x + 1      # fila y columna en el lienzo
            if ((x, y) in maze.pattern42_cells):
                canvas[cr][cc] = ColorType.SEED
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
    return canvas

if __name__ == "__main__":
    ejercicio_1()
    ejercicio_2("midnight")
    ejercicio_2("ocean")
    """
    h = 5
    w = 7
    maze = [[ColorType.FLOOR] * w for _ in range(h)]
    for i in range(h):
        maze[i][0] = ColorType.WALL
    for j in range(w):
        maze[0][j] = ColorType.WALL
    for i in range(h):
        maze[i][w - 1] = ColorType.WALL
    for j in range(w):
        maze[h - 1][j] = ColorType.WALL
    ejercicio_3(maze, w, h, "ocean")
    """
    config = MazeConfig.from_file("ac/con.txt")
    m = MazeController(config)
    max = m.model


    canvas = build_canvas(max)
    ejercicio_3(canvas, 2 * max.width + 1, 2 * max.height + 1, "synthwave")
