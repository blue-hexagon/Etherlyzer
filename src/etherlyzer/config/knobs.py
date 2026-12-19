import os
import shutil
from _thread import RLock
from collections.abc import Callable
from dataclasses import MISSING, dataclass, field, fields
from enum import Enum, StrEnum
from importlib.resources import files
from pathlib import Path
from typing import Any, get_type_hints

from dotenv import load_dotenv

from etherlyzer.config.dirs import DEFAULT_CACHE_DIR
from etherlyzer.core.interpretation.mac.constants import (
    AffixTolerance,
    SeparatorTolerance,
    ToleranceMatrix,
    TypoTolerance,
)


class MACCasing(StrEnum):
    UPPER = "upper"
    LOWER = "lower"


INTERVAL_ALIASES = {
    "hourly": 1,
    "daily": 24,
    "twice-weekly": 84,
    "weekly": 7 * 24,
    "fortnightly": 14 * 24,
    "twice-monthly": 15 * 24,
    "monthly": 30 * 24,
    "quarterly": 90 * 24,
    "yearly": 365 * 24,
}


@dataclass(slots=True, frozen=True)
class EtherlyzerKnobs:
    db_update_interval_hours: int = INTERVAL_ALIASES["weekly"]

    field_separator: str = ";"
    mac_separator: str = "."
    mac_block_size: int = 4
    mac_case: MACCasing = MACCasing.UPPER
    typo_tolerance: TypoTolerance = TypoTolerance.STRICT
    affix_tolerance: AffixTolerance = AffixTolerance.SEMI_STRICT
    separator_tolerance: SeparatorTolerance = SeparatorTolerance.STRICT
    expand_csv_output: bool = False
    show_sync_messages: bool = False
    debug_etherlyzer: bool = False
    tolerance_matrix: ToleranceMatrix = field(
        init=False,
        repr=False,
        compare=False,
        hash=False,
    )

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "tolerance_matrix",
            ToleranceMatrix(
                typo_tolerance=self.typo_tolerance,
                separator_tolerance=self.separator_tolerance,
                affix_tolerance=self.affix_tolerance,
            ),
        )


def try_find_project_env() -> Path | None:
    cwd = Path.cwd().resolve()

    for directory in (cwd, *cwd.parents):
        env_file = directory / "etherlyzer.env"

        if env_file.is_file():
            return env_file

    return None


def _load_environment() -> None:
    destination_env = try_find_project_env()

    if destination_env is None:
        DEFAULT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        destination_env = DEFAULT_CACHE_DIR / "etherlyzer.env"

        if not destination_env.is_file():
            template_env = files("etherlyzer").joinpath("etherlyzer.env")

            with template_env.open("rb") as src, destination_env.open("wb") as dst:
                shutil.copyfileobj(src, dst)

    load_dotenv(destination_env)


def _validate_knobs(knobs: EtherlyzerKnobs) -> None:
    if knobs.db_update_interval_hours <= 0:
        raise ValueError("DB_UPDATE_INTERVAL_HOURS must be greater than zero.")

    if len(knobs.field_separator) != 1:
        raise ValueError("FIELD_SEPARATOR must contain exactly one character.")

    if knobs.mac_separator not in {"", ":", "-", "."}:
        raise ValueError("MAC_SEPARATOR must be one of '', ':', '-', or '.'.")

    if knobs.mac_block_size not in {2, 4, 12}:
        raise ValueError("MAC_BLOCK_SIZE must be 2, 4, or 12.")


def knobs_builder(cls: type[EtherlyzerKnobs]) -> EtherlyzerKnobs:
    """Empty env-values specified in the env-file, are not equivalent to a None-value,
    they are equal to an empty string."""
    values = {}
    type_hints = get_type_hints(cls)

    for _field in fields(cls):
        if _field.name.upper() == "TOLERANCE_MATRIX":
            continue
        env_name = _field.name.upper()
        value = os.getenv(env_name)

        # ------------------------------------------------------------------ Value is None
        if value is None:
            if _field.default is not MISSING:
                values[_field.name] = _field.default
                continue
            if _field.default_factory is not MISSING:
                values[_field.name] = _field.default_factory()
                continue

            raise ValueError(f"Missing required environment variable {env_name}")

        type_ = type_hints[_field.name]
        # Resolve symbolic interval values before integer conversion.
        if _field.name == "db_update_interval_hours":
            value = str(INTERVAL_ALIASES.get(value.strip().lower(), value))

        # ------------------------------------------------------------------ Value is Bool
        if type_ is bool:
            normalized_value = value.strip().lower()
            if normalized_value in {"1", "true", "yes", "on"}:
                values[_field.name] = True
            elif normalized_value in {"0", "false", "no", "off"}:
                values[_field.name] = False

            else:
                raise ValueError(f"Invalid Boolean value for {env_name}: {value!r}")

        # ------------------------------------------------------------------ Value is Integer
        elif type_ is int:
            values[_field.name] = int(value)

        # ------------------------------------------------------------------ Value is Float
        elif type_ is float:
            values[_field.name] = float(value)

        # ------------------------------------------------------------------ Value is String
        elif type_ is str:
            if env_name == "DB_UPDATE_INTERVAL_HOURS":
                if value.lower() == "daily":
                    values[_field.name] = 24
                elif value.lower() == "weekly":
                    values[_field.name] = 7 * 24
                elif value.lower() == "monthly":
                    values[_field.name] = 30 * 24
                elif value.lower() == "quarterly":
                    values[_field.name] = 30 * 24 * 3
                elif value.lower() == "yearly":
                    values[_field.name] = 365 * 24
            else:
                values[_field.name] = value

        # ------------------------------------------------------------------ Value is Path
        elif type_ is Path:
            values[_field.name] = Path(value)

        # ------------------------------------------------------------------ Value is Enum
        elif isinstance(type_, type) and issubclass(type_, Enum):
            values[_field.name] = type_[value.strip().upper()]

        else:
            raise TypeError(f"Unsupported config type: {type_}")

    return cls(**values)


def load_knobs() -> EtherlyzerKnobs:
    _load_environment()
    knobs = knobs_builder(EtherlyzerKnobs)
    _validate_knobs(knobs)
    return knobs


class KnobsProxy:
    """Lazy, replaceable access to EtherLyzer's configuration."""

    __slots__ = ("_instance", "_loader", "_lock")

    def __init__(
        self,
        loader: Callable[[], EtherlyzerKnobs],
    ) -> None:
        self._instance: EtherlyzerKnobs | None = None
        self._loader = loader
        self._lock = RLock()

    @property
    def current(self) -> EtherlyzerKnobs | None:
        with self._lock:
            if self._instance is None:
                knobs = self._loader()
                _validate_knobs(knobs)
                self._instance = knobs

            return self._instance

    def configure(self, knobs: EtherlyzerKnobs) -> None:
        _validate_knobs(knobs)

        with self._lock:
            self._instance = knobs

    def set_loader(
        self,
        loader: Callable[[], EtherlyzerKnobs],
    ) -> None:
        with self._lock:
            self._loader = loader
            self._instance = None

    def reset(self) -> None:
        with self._lock:
            self._loader = load_knobs
            self._instance = None

    def __getattr__(self, name: str) -> Any:
        return getattr(self.current, name)


def configure(knobs: EtherlyzerKnobs) -> None:
    etherlyzer_knobs.configure(knobs)


def configure_loader(
    loader: Callable[[], EtherlyzerKnobs],
) -> None:
    etherlyzer_knobs.set_loader(loader)


def get_knobs() -> EtherlyzerKnobs | None:
    return etherlyzer_knobs.current


def reset_configuration() -> None:
    etherlyzer_knobs.reset()


etherlyzer_knobs = KnobsProxy(load_knobs)
