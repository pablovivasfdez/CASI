import sys
from enum import Enum, auto
from dataclasses import dataclass
from types import MappingProxyType as MappProxyType
from typing import (
    Any, Callable,
    TextIO, Protocol
)


class MenuAction(Enum):
    """Enum representing the possible actions in a menu."""
    DISPLAY_MAZE_MENU_OPTION = auto()
    REGENERATE_MAZE_MENU_OPTION = auto()
    SELECT_MAZE_WALL_COLOR_MENU_OPTION = auto()
    SELECT_MAZE_THEME_MENU_OPTION = auto()
    SELECT_MAZE_RENDERER_MENU_OPTION = auto()
    SELECT_MAZE_GEN_ALGORITHM_MENU_OPTION = auto()
    SELECT_MAZE_SOLV_ALGORITHM_MENU_OPTION = auto()
    SET_ENTRY_POINT_MENU_OPTION = auto()
    SET_EXIT_POINT_MENU_OPTION = auto()
    SELECT_42_PATTERN_COLOR_MENU_OPTION = auto()
    SHOW_SHORTEST_PATH_MENU_OPTION = auto()
    HIDE_SHORTEST_PATH_MENU_OPTION = auto()
    EXIT_PROGRAM_MENU_OPTION = auto()


class MenuActions(Protocol):
    def display_menu(self) -> None:
        ...
    def regenerate_maze(self) -> None:
        ...
    def select_maze_wall_color(self) -> None:
        ...
    def select_app_theme(self) -> None:
        ...
    def select_app_renderer(self) -> None:
        ...
    def select_maze_gen_algorithm(self) -> None:
        ...
    def select_maze_solv_algorithm(self) -> None:
        ...
    def select_entry_point(self) -> None:
        ...
    def select_exit_point(self) -> None:
        ...
    def select_42_pattern_color(self) -> None:
        ...
    def show_shortest_path(self) -> None:
        ...
    def hide_shortest_path(self) -> None:
        ...
    def exit_program(self) -> None:
        ...


@dataclass(frozen=True)
class MenuOption:
    """Represents an option in the menu."""
    key: str
    label: str
    action: MenuAction


DISPLAY_MAZE_MENU_OPTION = MenuOption(
    key="1", label="Display Maze",
    action=MenuAction.DISPLAY_MAZE_MENU_OPTION
)
REGENERATE_MAZE_MENU_OPTION = MenuOption(
    key="2", label="Re-generate a new maze",
    action=MenuAction.REGENERATE_MAZE_MENU_OPTION
)
SELECT_MAZE_WALL_COLOR_MENU_OPTION = MenuOption(
    key="3", label="Select Maze Wall Color",
    action=MenuAction.SELECT_MAZE_WALL_COLOR_MENU_OPTION
)
SELECT_APP_THEME_MENU_OPTION = MenuOption(
    key="4", label="Select Maze Theme",
    action=MenuAction.SELECT_MAZE_THEME_MENU_OPTION
)
SELECT_APP_RENDERER_MENU_OPTION = MenuOption(
    key="5", label="Select Maze Renderer",
    action=MenuAction.SELECT_MAZE_RENDERER_MENU_OPTION
)
SELECT_MAZE_GEN_ALGORITHM_MENU_OPTION = MenuOption(
    key="6", label="Select Maze Generation Algorithm",
    action=MenuAction.SELECT_MAZE_GEN_ALGORITHM_MENU_OPTION
)
SELECT_MAZE_SOLV_ALGORITHM_MENU_OPTION = MenuOption(
    key="7", label="Select Maze Solution Algorithm",
    action=MenuAction.SELECT_MAZE_SOLV_ALGORITHM_MENU_OPTION
)
SET_ENTRY_POINT_MENU_OPTION = MenuOption(
    key="8", label="Set Entry Point",
    action=MenuAction.SET_ENTRY_POINT_MENU_OPTION
)
SET_EXIT_POINT_MENU_OPTION = MenuOption(
    key="9", label="Set Exit Point",
    action=MenuAction.SET_EXIT_POINT_MENU_OPTION
)
SELECT_42_PATTERN_COLOR_MENU_OPTION = MenuOption(
    key="10", label="Select 42 Pattern Color",
    action=MenuAction.SELECT_42_PATTERN_COLOR_MENU_OPTION
)
SHOW_SHORTEST_PATH_MENU_OPTION = MenuOption(
    key="11", label="Show Shortest Path",
    action=MenuAction.SHOW_SHORTEST_PATH_MENU_OPTION
)
HIDE_SHORTEST_PATH_MENU_OPTION = MenuOption(
    key="12", label="Hide Shortest Path",
    action=MenuAction.HIDE_SHORTEST_PATH_MENU_OPTION
)
EXIT_PROGRAM_MENU_OPTION = MenuOption(
    key="13", label="Exit Program",
    action=MenuAction.EXIT_PROGRAM_MENU_OPTION
)

class MenuController:
    def __init__(self, menu_actions: MenuActions):
        self.input_stream: TextIO | Any = sys.stdin
        self.output_stream: TextIO | Any = sys.stdout
        self._menu_actions = menu_actions
        self._menu_options: MappProxyType[str, MenuOption] = MappProxyType({
            menu_option.key: menu_option for menu_option in (
                DISPLAY_MAZE_MENU_OPTION, REGENERATE_MAZE_MENU_OPTION,
                SELECT_MAZE_WALL_COLOR_MENU_OPTION,
                SELECT_APP_THEME_MENU_OPTION,
                SELECT_APP_RENDERER_MENU_OPTION,
                SELECT_MAZE_GEN_ALGORITHM_MENU_OPTION,
                SELECT_MAZE_SOLV_ALGORITHM_MENU_OPTION,
                SET_ENTRY_POINT_MENU_OPTION, SET_EXIT_POINT_MENU_OPTION,
                SELECT_42_PATTERN_COLOR_MENU_OPTION,
                SHOW_SHORTEST_PATH_MENU_OPTION,
                HIDE_SHORTEST_PATH_MENU_OPTION, EXIT_PROGRAM_MENU_OPTION
            )
        })
        self._menu_action_handlers: dict[MenuAction, Callable[[], None]] = {
            MenuAction.DISPLAY_MAZE_MENU_OPTION:
                self._menu_actions.display_maze,
            MenuAction.REGENERATE_MAZE_MENU_OPTION:
                self._menu_actions.regenerate_maze,
            MenuAction.SELECT_MAZE_WALL_COLOR_MENU_OPTION:
                self._menu_actions.select_maze_wall_color,
            MenuAction.SELECT_APP_THEME_MENU_OPTION:
                self._menu_actions.select_app_theme,
            MenuAction.SELECT_APP_RENDERER_MENU_OPTION:
                self._menu_actions.select_app_renderer,
            MenuAction.SELECT_MAZE_GEN_ALGORITHM_MENU_OPTION:
                self._menu_actions.select_maze_gen_algorithm,
            MenuAction.SELECT_MAZE_SOLV_ALGORITHM_MENU_OPTION:
                self._menu_actions.select_maze_solv_algorithm,
            MenuAction.SET_ENTRY_POINT_MENU_OPTION:
                self._menu_actions.set_entry_point,
            MenuAction.SET_EXIT_POINT_MENU_OPTION:
                self._menu_actions.set_exit_point,
            MenuAction.SELECT_42_PATTERN_COLOR_MENU_OPTION:
                self._menu_actions.select_42_pattern_color,
            MenuAction.SHOW_SHORTEST_PATH_MENU_OPTION:
                self._menu_actions.show_shortest_path,
            MenuAction.HIDE_SHORTEST_PATH_MENU_OPTION:
                self._menu_actions.hide_shortest_path,
            MenuAction.EXIT_PROGRAM_MENU_OPTION:
                self._menu_actions.exit_program
        }

    def _execute_action(self, action: MenuAction) -> None:
        handler: Callable[[], None] = self._menu_action_handlers.get(action)
        raise ValueError(
            f"Unsupported menu action: {action}"
        ) if handler is None else handler()

    def handle_choice(self, user_choice: str) -> None:
        option: MenuOption = self._menu_options.get(user_choice)
        return output_stream.write(
            f"Invalid choice: {user_choice}\n"
        ) if option is None else self._execute_action(option.action)





""" ESTO PUEDE SER UTIL EN EL RENDERER DEL MENU EN TERMINAL CREO
Una consideración importante: tus métodos actuales utilizan print() e input().
curses controla la terminal y puede interferir con esas operaciones.


En el ejemplo he añadido curses.endwin() antes de ejecutar la opción, para que puedas probarlas con la terminal normal.
Si quieres que, después de ejecutar una opción, el menú siga funcionando de forma fiable,
    conviene restaurar el modo curses tras cada acción y gestionar los mensajes de resultado dentro de la interfaz.

Con esto ya tienes la base de navegación por flechas.
No necesitas implementar todavía el generador ni el solver para probarla:
    puedes seleccionar las opciones que ya tienes y comprobar que se ejecutan cuando pulsas Enter.


def on_key_press(keycode, param):
    if keycode == KEY_UP:
        menu.move_up()

    elif keycode == KEY_DOWN:
        menu.move_down()

    elif keycode == KEY_ENTER:
        menu.select_current_option()

    elif keycode == KEY_ESC:
        menu.exit_program()

    return 0

"""