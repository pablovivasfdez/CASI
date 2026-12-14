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


















###########################################################################################################
from themes import MAZE_THEMES, MazeRendererEnum, ColorType
from core import Maze, Direction, STEP
from controllers.MazeController import MazeController
from config import MazeConfig
import curses
import os
import sys
from typing import TextIO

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
    for x in range(maze.width * 2 + 1):
        cr, cc = 0, x      # fila y columna en el lienzo
        canvas[cr][cc] = ColorType.OUTER
        canvas[cr][cc] = ColorType.OUTER
        canvas[maze.height * 2][cc] = ColorType.OUTER
        canvas[maze.height * 2][cc - 1] = ColorType.OUTER

    
    for y in range(maze.height * 2 + 1):
        cr, cc = y, 0      # fila y columna en el lienzo
        canvas[cr][cc] = ColorType.OUTER
        canvas[cr - 1][cc] = ColorType.OUTER
        canvas[cr][2 * maze.width] = ColorType.OUTER
        canvas[cr - 1][2  * maze.width] = ColorType.OUTER
    
    
    if path is not None:
        paint_path(canvas, maze, path)
    return canvas


def ejercicio_3(screen: "curses.window", maze: list[list[ColorType]],
                w: int, h: int, theme_name: str) -> None:
    palette = MAZE_THEMES[theme_name].get_palette(MazeRendererEnum.TERMINAL)
    pairs: dict[int, int] = {}
    max_y, max_x = screen.getmaxyx()
    for i in range(min(h, max_y)):
        for j in range(min(w, (max_x - 1) // 2)):
            color = palette.get(maze[i][j])
            if color not in pairs:
                pairs[color] = len(pairs) + 1
                curses.init_pair(pairs[color], color, color)
            screen.addstr(i, j * 2, "  ", curses.color_pair(pairs[color]))


def app(screen: "curses.window", maze: Maze, path: str,
        theme_name: str) -> None:
    curses.curs_set(0)
    curses.start_color()
    moves = {
        curses.KEY_UP: (Direction.NORTH, 0, -1),
        curses.KEY_DOWN: (Direction.SOUTH, 0, 1),
        curses.KEY_LEFT: (Direction.WEST, -1, 0),
        curses.KEY_RIGHT: (Direction.EAST, 1, 0),
    }
    x, y = maze.entry
    show_path = False
    w, h = 2 * maze.width + 1, 2 * maze.height + 1

    while True:
        screen.erase()
        canvas = build_canvas(maze, path if show_path else None)
        ejercicio_3(screen, canvas, w, h, theme_name)

        max_y, max_x = screen.getmaxyx()
        row, col = 2 * y + 1, (2 * x + 1) * 2
        if row < max_y and col + 2 < max_x:
            screen.addstr(row, col, "@@", curses.A_REVERSE)
        if h < max_y:
            text = "Flechas: mover | P: camino | Q: salir"
            if (x, y) == maze.exit:
                text = "¡Has llegado! Q: salir"
            screen.addstr(h, 0, text[:max_x - 1])
        screen.refresh()

        key = screen.getch()
        if key in (ord("q"), ord("Q")):
            break
        if key in (ord("p"), ord("P")):
            show_path = not show_path
        elif key in moves:
            direction, dx, dy = moves[key]
            nx, ny = x + dx, y + dy
            inside = 0 <= nx < maze.width and 0 <= ny < maze.height
            if inside and not maze.has_wall(x, y, direction):
                x, y = nx, ny


def render(maze: Maze, path: str, theme_name: str,
           input_stream: TextIO = sys.stdin,
           output_stream: TextIO = sys.stdout) -> None:
    output_stream.flush()
    saved_in, saved_out = os.dup(0), os.dup(1)
    try:
        os.dup2(input_stream.fileno(), 0)
        os.dup2(output_stream.fileno(), 1)
        curses.wrapper(app, maze, path, theme_name)
    finally:
        os.dup2(saved_in, 0)
        os.dup2(saved_out, 1)
        os.close(saved_in)
        os.close(saved_out)


if __name__ == "__main__":
    config = MazeConfig.from_file("ac/con.txt")
    m = MazeController(config)
    render(m.get_model(), m.get_shortest_path(), "obsidian")
