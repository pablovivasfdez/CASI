"""Carga y validación del fichero de configuración (Python 3.10+)."""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any, Final, Iterable, Optional

from pydantic import (
    BaseModel, ConfigDict, Field, ValidationError, model_validator
)

from te import (
    DEFAULT_MAZE_RENDERER,
    DEFAULT_MAZE_THEME,
    MAZE_RENDERERS,
    MAZE_THEMES,
    MazeRendererEnum,
    MazeThemeEnum,
)

try:
    from enum import StrEnum  # Python 3.11+
except ImportError:  # Python 3.10
    class StrEnum(str, Enum):  # type: ignore[no-redef]
        """Equivalente mínimo de StrEnum para Python 3.10."""

        def __str__(self) -> str:
            return str(self.value)


class MazeAlgorithmGen(StrEnum):
    """Algoritmos de generación disponibles."""
    BFS_ALGORITHM = "bfs"
    HUNT_AND_KILL = "hunt_and_kill"


class MazeAlgorithmSolv(StrEnum):
    """Algoritmos de resolución disponibles."""
    A_STAR = "a_star"
    HUNT_AND_KILL = "recursive_backtracker"


MANDATORY_KEYS: Final[tuple[str, ...]] = (
    "WIDTH", "HEIGHT", "ENTRY", "EXIT",
    "OUTPUT_FILE", "PERFECT",
)
OPTIONAL_KEYS: Final[tuple[str, ...]] = (
    "SEED", "THEME", "RENDERER",
    "ALGORITHM_GEN", "ALGORITHM_SOLV",
)
KNOWN_KEYS: Final[frozenset[str]] = frozenset(
    MANDATORY_KEYS + OPTIONAL_KEYS
)
DEFAULT_ALGORITHM_SOLV: Final[str] = MazeAlgorithmSolv.A_STAR.value
DEFAULT_ALGORITHM_GEN: Final[str] = MazeAlgorithmGen.BFS_ALGORITHM.value
DEFAULT_SEED: Final[int] = None


class ConfigError(ValueError):
    """Error de configuración con un mensaje comprensible.

    TODO: poner este mismo __str__ también en MazeError.
    """

    def __str__(self) -> str:
        """Devuelve el mensaje con el nombre del error."""
        if not self.args:
            return f"Config error desconocido: {self.__class__.__name__}"
        return f"Config error {self.__class__.__name__}: {self.args[0]}"


class AppConfigParser:
    """Convierte el texto ``KEY=VALUE`` en un diccionario tipado."""

    def __init__(self, text_to_parse: str) -> None:
        """Guarda el texto que se va a analizar."""
        self.text_to_parse: str = text_to_parse

    def _strip_comment(self, raw_line: str) -> str:
        """Elimina comentarios completos o al final de una línea."""
        line = raw_line.strip()
        if not line or line.startswith("#"):
            return ""
        return line.split("#", 1)[0].strip()

    def _parse_int(self, name: str, raw: str) -> int:
        """Convierte un valor en entero con un error claro."""
        try:
            return int(raw)
        except ValueError as error:
            raise ConfigError(
                f"{name} debe ser un número entero "
                f"(valor recibido: '{raw}')."
            ) from error

    def _parse_positive_int(self, name: str, raw: str) -> int:
        """Convierte un valor en un entero mayor que cero."""
        value = self._parse_int(name, raw)
        if value <= 0:
            raise ConfigError(
                f"{name} debe ser mayor que cero "
                f"(valor recibido: {value})."
            )
        return value

    def _parse_bool(self, name: str, raw: str) -> bool:
        """Convierte ``true`` o ``false`` sin distinguir mayúsculas."""
        value = raw.strip().lower()
        if value == "true":
            return True
        if value == "false":
            return False
        raise ConfigError(
            f"{name} debe ser true o false "
            f"(valor recibido: '{raw}')."
        )

    def _parse_coordinates(self, name: str, raw: str) -> tuple[int, int]:
        """Convierte un valor ``x,y`` en una tupla de enteros."""
        parts = raw.split(",")
        if len(parts) != 2:
            raise ConfigError(
                f"{name} debe tener el formato x,y "
                f"(valor recibido: '{raw}')."
            )
        try:
            x = int(parts[0].strip())
            y = int(parts[1].strip())
        except ValueError as error:
            raise ConfigError(
                f"{name} debe tener el formato x,y con números enteros "
                f"(valor recibido: '{raw}')."
            ) from error
        return x, y

    def _parse_choice(
        self, name: str, raw: str, allowed: Iterable[str]
    ) -> str:
        """Normaliza y valida un valor de una lista cerrada."""
        options = tuple(str(item) for item in allowed)
        value = str(raw).strip().lower()
        if value not in options:
            names = ", ".join(options)
            raise ConfigError(
                f"{name} no válido: '{raw}'. Valores permitidos: {names}."
            )
        return value

    def _parse_config_values(self, text: str) -> dict[str, str]:
        """Extrae las claves y valores del contenido del fichero."""
        config_values: dict[str, str] = {}
        for number, raw_line in enumerate(text.splitlines(), start=1):
            line = self._strip_comment(raw_line)
            if not line:
                continue
            if line.count("=") == 0:
                raise ConfigError(
                    f"Error at line {number}: falta el carácter '=' "
                    "(el formato debe ser KEY=VALUE)."
                )
            if line.count("=") > 1:
                raise ConfigError(
                    f"Error at line {number}: "
                    "There must be one '=' per line."
                )
            raw_key, raw_value = line.split("=", 1)
            key = raw_key.strip().upper()
            value = raw_value.strip()
            if not key:
                raise ConfigError(
                    f"Error at line {number}: The key can't be empty."
                )
            if key not in KNOWN_KEYS:
                raise ConfigError(
                    f"Error at line {number}: The given key is unknown."
                    f" Has incorrect format: '{key}'."
                )
            if key in config_values:
                raise ConfigError(
                    f"Error at line {number}: "
                    f"The given key is duplicated: '{key}'."
                )
            if not value:
                raise ConfigError(
                    f"Error at line {number}: "
                    f"The value of key '{key}' can't be empty. "
                    "There must exist a value parameter."
                )
            config_values[key] = value
        return config_values

    def build_config(self) -> dict[str, Any]:
        """Construye la configuración tipada a partir de los valores."""
        config_values = self._parse_config_values(self.text_to_parse)
        missing = [
            key for key in MANDATORY_KEYS if key not in config_values
        ]
        if missing:
            names = ", ".join(missing)
            raise ConfigError(f"Faltan claves obligatorias: {names}.")
        width = self._parse_positive_int("WIDTH", config_values["WIDTH"])
        height = self._parse_positive_int("HEIGHT", config_values["HEIGHT"])
        entry = self._parse_coordinates("ENTRY", config_values["ENTRY"])
        exit_position = self._parse_coordinates("EXIT", config_values["EXIT"])
        for name, position in (("ENTRY", entry), ("EXIT", exit_position)):
            x, y = position
            if not (0 <= x < width and 0 <= y < height):
                raise ConfigError(
                    f"{name} ({x},{y}) está fuera del laberinto "
                    f"de {width}x{height}."
                )
        if entry == exit_position:
            raise ConfigError("ENTRY y EXIT deben ocupar celdas distintas.")
        perfect = self._parse_bool("PERFECT", config_values["PERFECT"])
        maze_seed = (
            self._parse_int("SEED", config_values["SEED"])
            if "SEED" in config_values else DEFAULT_SEED
        )
        algorithm_gen = self._parse_choice(
            "ALGORITHM_GEN",
            config_values.get("ALGORITHM_GEN", DEFAULT_ALGORITHM_GEN),
            tuple(item.value for item in MazeAlgorithmGen),
        )
        algorithm_solv = self._parse_choice(
            "ALGORITHM_SOLV",
            config_values.get("ALGORITHM_SOLV", DEFAULT_ALGORITHM_SOLV),
            tuple(item.value for item in MazeAlgorithmSolv),
        )
        theme = self._parse_choice(
            "THEME",
            config_values.get("THEME", DEFAULT_MAZE_THEME.value),
            MAZE_THEMES.keys(),
        )
        renderer = self._parse_choice(
            "RENDERER",
            config_values.get("RENDERER", DEFAULT_MAZE_RENDERER.value),
            MAZE_RENDERERS,
        )
        return {
            "maze_width": width,
            "maze_height": height,
            "maze_entry": entry,
            "maze_exit": exit_position,
            "output_file": config_values["OUTPUT_FILE"],
            "perfect": perfect,
            "maze_seed": maze_seed,
            "maze_algorithm_gen": algorithm_gen,
            "maze_algorithm_solv": algorithm_solv,
            "maze_theme": theme,
            "maze_renderer_type": renderer,
        }


class AppConfig(BaseModel):
    """Configuración de generación y render del laberinto (pydantic).

    Attributes:
        maze_width: Ancho del laberinto.
        maze_height: Alto del laberinto.
        maze_entry: Coordenadas de entrada (x, y).
        maze_exit: Coordenadas de salida (x, y).
        output_file: Nombre del fichero de salida.
        perfect: Si el laberinto es perfecto (sin bucles).
        maze_seed: Semilla de generación.
        maze_algorithm_gen: Algoritmo de generación.
        maze_algorithm_solv: Algoritmo de resolución.
        maze_theme: Tema de colores.
        maze_renderer_type: Tipo de renderer.

    Raises:
        ValueError: Si entrada o salida están fuera de los límites o son
            la misma celda, o si algún valor no es válido.
    """

    model_config = ConfigDict(validate_assignment=True)

    maze_width: int = Field(gt=0, description="Width of the maze")
    maze_height: int = Field(gt=0, description="Height of the maze")
    maze_entry: tuple[int, int] = Field(
        min_length=2, max_length=2,
        description="Coordinates of the maze entry point (x,y)",
    )
    maze_exit: tuple[int, int] = Field(
        min_length=2, max_length=2,
        description="Coordinates of the maze exit point (x,y)",
    )
    output_file: str = Field(
        min_length=1, description="Output filename for the maze"
    )
    perfect: bool = Field(
        default=False, description="Indicates if the maze is perfect"
    )
    maze_seed: Optional[int] = Field(
        default=DEFAULT_SEED, description="Seed for maze generation."
    )
    maze_algorithm_gen: Optional[MazeAlgorithmGen] = Field(
        default=MazeAlgorithmGen(DEFAULT_ALGORITHM_GEN),
        description="Algorithm used for maze generation.",
    )
    maze_algorithm_solv: Optional[MazeAlgorithmSolv] = Field(
        default=MazeAlgorithmSolv(DEFAULT_ALGORITHM_SOLV),
        description="Algorithm used for maze solving.",
    )
    maze_theme: Optional[MazeThemeEnum] = Field(
        default=DEFAULT_MAZE_THEME,
        description="Theme used for maze rendering.",
    )
    maze_renderer_type: Optional[MazeRendererEnum] = Field(
        default=DEFAULT_MAZE_RENDERER,
        description="Renderer used for maze rendering.",
    )

    @model_validator(mode="after")
    def validate_coordinates(self) -> AppConfig:
        """Comprueba que entrada y salida son válidas."""
        x, y = self.maze_entry
        if not (0 <= x < self.maze_width and 0 <= y < self.maze_height):
            raise ValueError(
                "Invalid configuration: Maze entry is out of bounds."
            )
        x, y = self.maze_exit
        if not (0 <= x < self.maze_width and 0 <= y < self.maze_height):
            raise ValueError(
                "Invalid configuration: Maze exit is out of bounds."
            )
        if self.maze_entry == self.maze_exit:
            raise ValueError(
                "Invalid configuration: Maze exit can't be the same "
                "as entry."
            )
        # TODO: comprobar que tampoco pertenecen al patrón 42 (logo).
        return self

    @classmethod
    def from_file(cls, path: str | Path) -> AppConfig:
        """Carga y valida un fichero de configuración.

        Args:
            path: Ruta del fichero ``KEY=VALUE``.

        Returns:
            La configuración ya validada.

        Raises:
            ConfigError: Si el fichero no existe, no se puede leer o
                contiene algún valor inválido.

        Usage:
            maze_config = AppConfig.from_file("config.txt")
        """
        config_path = Path(path)
        try:
            text = config_path.read_text(encoding="utf-8-sig")
        except FileNotFoundError as error:
            raise ConfigError(
                f"No se encontró el fichero de configuración: {config_path}"
            ) from error
        except UnicodeError as error:
            raise ConfigError(
                f"El fichero de configuración no está en UTF-8: "
                f"{config_path}"
            ) from error
        except OSError as error:
            raise ConfigError(
                "No se pudo leer el fichero de configuración "
                f"{config_path}: {error}"
            ) from error
        try:
            return cls(**AppConfigParser(text).build_config())
        except (ConfigError, ValidationError) as error:
            raise ConfigError(
                f"Error en el fichero de configuración {config_path}: "
                f"{error}"
            ) from error

    def __str__(self) -> str:
        """Devuelve la configuración en varias líneas."""
        return (
            f"Width: {self.maze_width}\n"
            f"Height: {self.maze_height}\n"
            f"Maze Entry: {self.maze_entry}\n"
            f"Maze Exit: {self.maze_exit}\n"
            f"Perfect: {self.perfect}\n"
            f"Output File: {self.output_file}\n"
            f"Seed: {self.maze_seed}\n"
            f"Maze Algorithm Gen: {self.maze_algorithm_gen}\n"
            f"Maze Algorithm Solv: {self.maze_algorithm_solv}\n"
            f"Theme: {self.maze_theme}\n"
            f"Renderer: {self.maze_renderer_type}"
        )


# Alias: el controlador importa ``MazeConfig``.
MazeConfig = AppConfig


# Posibles errores en config.txt:
#   HEIGH          -> clave inexistente (falta la T final).
#   _HEIGHT        -> clave inexistente (la barra baja no pertenece).
#   HEIGHT         -> sin '=' ni valor.
#   HEIGHT=        -> sin valor.
#   HEIGHT15       -> falta el '=' entre la clave y el valor.
#   HEIGHTHEIGHT=15 -> clave duplicada en la misma línea.
#   HEIGHT==15     -> dos '=' en la línea.
#   HEIGHT=   15   -> el valor debe ser aceptado.
#   HEIGHT   =15   -> ¿la clave debe ser aceptada?
#
# Orden de comprobaciones:
#   1. El fichero existe (file not found).
#   2. La sintaxis es correcta (bad syntax).
#   3. Los parámetros son posibles (impossible maze parameters).
#   4. La configuración es válida (invalid configuration).