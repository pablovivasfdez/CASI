from config import AppConfig
from renderers import (
    MazeRenderer, MenuRenderer, AppRenderer
)
from themes import (
    MAZE_THEMES, MAZE_RENDERERS,
    MAZE_GEN_ALGORITHMS, MAZE_SOLV_ALGORITHMS
)
from controllers import MazeController, MenuController


class AppController:
    def __init__(self, app_config: AppConfig):
        self._app_config: AppConfig = app_config
        # Controladores
        self._maze_controller = MazeController(maze=self.maze)
        self._menu_controller = MenuController(menu_actions=self)
        # REVISAR DESDE AQUI EN ADELANTE
        self._maze_renderer: MazeRenderer = MazeRenderer(app_config.maze_renderer_type)
        self._menu_renderer: MenuRenderer = MenuRenderer(app_config.maze_renderer_type)
        self._app_renderer: AppRenderer = AppRenderer(
            menu_renderer=MenuRenderer(),
            maze_renderer=MazeRenderer()
        )

    def run_app(self) -> None:
        """Inicia la aplicación."""
        # 1 -> Generas la solucion del maze
        # self._maze_controller.generate_maze_solution()
        # 2 -> Renderizas el maze y despues el menu
        # self._app_renderer.render_app(self._app_config)

    # FUNCIONES RELATIVAS A MENU-CONTROLLER
    def display_maze(self) -> None:
        # MazeRenderer
        print("Displaying the maze...")
        # self._maze_renderer.render_maze(self.maze)

    def regenerate_maze(self) -> None:
        # MazeController
        print("Regenerating a new maze ...")
        # SE UTILIZARA CUANDO SE CAMBIE UN THEME POR EJEMPLO Y HAYA QUE MOSTRAR EL MAZE CON EL NUEVO THEME
        # self._maze_controller.regenerate_maze()

    def select_maze_wall_color(self) -> None:
        # MazeController
        print("Selecting maze wall color...")
        # Implement the logic to select maze wall color.

    def select_42_pattern_colour(self) -> None:
        # MazeController
        print("Displaying 42 pattern colour...")
        # Implement the logic to display the 42 pattern colour

    def _check_valid_option(self, choice: str, options: list[str]) -> bool:
        """Check if the user's choice is a valid option."""
        return choice.isdigit() and 0 <= int(choice) < len(options)
    
    def select_app_theme(self) -> None:
        # OK-VALIDAR
        print("Selecting the theme ...")
        maze_themes: list[str] = MAZE_THEMES.keys()
        print(f"Selected theme: {self._app_config.maze_theme}")
        print("Available Maze Themes:")
        for index, theme in enumerate(maze_themes):
            print(f"{index}: {theme}")
        choice = input("Select a maze theme: ").strip()
        while not self._check_valid_option(choice, maze_themes):
            print("Invalid choice. Please try again.")
            choice = input("Select a theme: ").strip()
        self._app_config.maze_theme = maze_themes[int(choice)]
        print(f"Selected theme: {self._app_config.maze_theme}")
        # CUIDADO, CADA VEZ QUE SE CAMBIA EL THEME HAY QUE EJECUTAR display_maze() con el nuevo tema y visualizarlo creo(con la opcion display-maze).

    def select_app_renderer(self) -> None:
        # OK-VALIDAR
        print("Selecting the maze renderer ...")
        maze_renderers: list[str] = MAZE_RENDERERS.keys()
        print(f"Selected renderer: {self._app_config.maze_renderer_type}")
        print("Available Maze Renderers:")
        for index, theme in enumerate(maze_renderers):
            print(f"{index}: {theme}")
        choice = input("Select a maze renderer: ").strip()
        while not self._check_valid_option(choice, maze_renderers):
            print("Invalid choice. Please try again.")
            choice = input("Select a maze renderer: ").strip()
        self._app_config.maze_renderer_type = maze_renderers[int(choice)]
        print(f"Selected renderer: {self._app_config.maze_renderer_type}")

    def select_maze_gen_algorithm(self) -> None:
        # OK-VALIDAR
        print("Selecting maze generation algorithm...")
        maze_gen_algorithms: list[str] = MAZE_GEN_ALGORITHMS.keys()
        print(f"Selected algorithm: {self._app_config.maze_algorithm_gen}")
        print("Available Maze Generation Algorithms:")
        for index, algorithm in enumerate(maze_gen_algorithms):
            print(f"{index}: {algorithm}")
        choice = input("Select a maze generation algorithm: ").strip()
        while not self._check_valid_option(choice, maze_gen_algorithms):
            print("Invalid choice. Please try again.")
            choice = input("Select a maze generation algorithm: ").strip()
        self._app_config.maze_algorithm_gen = maze_gen_algorithms[int(choice)]
        print(f"Selected algorithm: {self._app_config.maze_algorithm_gen}")

    def select_maze_solv_algorithm(self) -> None:
        # OK-VALIDAR
        print("Selecting maze solving algorithm...")
        maze_solv_algorithms: list[str] = MAZE_SOLV_ALGORITHMS.keys()
        print(f"Selected algorithm: {self._app_config.maze_algorithm_solv}")
        print("Available Maze Solving Algorithms:")
        for index, algorithm in enumerate(maze_solv_algorithms):
            print(f"{index}: {algorithm}")
        choice = input("Select a maze solving algorithm: ").strip()
        while not self._check_valid_option(choice, maze_solv_algorithms):
            print("Invalid choice. Please try again.")
            choice = input("Select a maze solving algorithm: ").strip()
        self._app_config.maze_algorithm_solv = maze_solv_algorithms[int(choice)]
        print(f"Selected algorithm: {self._app_config.maze_algorithm_solv}")

    def set_entry_point(self) -> None:
        # OK-VALIDAR
        print("Setting entry point...")
        x, y = input(
            "Set the coordinates for the entry point(x,y): "
        ).strip().split(",", 2)
        valid_width = 0 <= x < self._app_config.maze_width
        valid_height = 0 <= y < self._app_config.maze_height
        while not valid_width and valid_height:
            print("Invalid coordinates. Please try again.")
            x, y = input(
                "Set the coordinates for the entry point(x,y): "
            ).strip().split(",", 2)
        self._app_config.maze_entry = (x, y)
        """ CUIDADO:
        HAY QUE VER SI SE HAN DE ABRIR O CERRAR CELDAS CUANDO SE ESTABLECE UN PUNTO DE ENTRADA EN WALLS CERRADOS
        NUNCA PODRA SER EL 42(LA SEED) O EL OTRO PUNTO(EL DE SALIDA) -> HACER EN model_validator de pydantic
        """

    def set_exit_point(self) -> None:
        # OK-VALIDAR
        print("Setting exit point...")
        x, y = input(
            "Set the coordinates for the exit point(x,y): "
        ).strip().split(",", 2)
        valid_width = 0 <= x < self._app_config.maze_width
        valid_height = 0 <= y < self._app_config.maze_height
        while not valid_width and valid_height:
            print("Invalid coordinates. Please try again.")
            x, y = input(
                "Set the coordinates for the exit point(x,y): "
            ).strip().split(",", 2)
        self._app_config.maze_exit = (x, y)
        """ CUIDADO:
        HAY QUE VER SI SE HAN DE ABRIR O CERRAR CELDAS CUANDO SE ESTABLECE UN PUNTO DE SALIDA EN WALLS CERRADOS
        NUNCA PODRA SER EL 42(LA SEED) O EL OTRO PUNTO(EL DE ENTRADA) -> HACER EN model_validator de pydantic
        """

    def show_shortest_path(self) -> None:
        # MazeRenderer
        print("Showing the shortest path ...")
        # Implement the logic to show the shortest path from entry to exit

    def hide_shortest_path(self) -> None:
        # MazeRenderer
        print("Hiding the shortest path ...")
        # Implement the logic to hide the shortest path from entry to exit

    def exit_program(self) -> None:
        # AppController
        print("Exiting program ...")
        # self.running = False
        exit()

    # FUNCIONES RELATIVAS A MAZE-CONTROLLER
