"""Configuration loading: packaged defaults, optionally overridden by a user YAML file."""
from __future__ import annotations

import copy
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Any

import yaml

PACKAGE_DIR = Path(__file__).resolve().parent
FONTS_DIR = PACKAGE_DIR / "fonts"
TEMPLATES_DIR = PACKAGE_DIR / "templates"

MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
          "septiembre", "octubre", "noviembre", "diciembre"]
DAY_ABBR = ["LUN", "MAR", "MIÉ", "JUE", "VIE", "SÁB", "DOM"]
DAY_NAMES = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


class ConfigError(ValueError):
    """Raised when the configuration or the input data cannot be used."""


def _deep_merge(base: dict, override: dict) -> dict:
    out = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _deep_merge(out[key], value)
        else:
            out[key] = value
    return out


@dataclass
class Config:
    raw: dict[str, Any]

    def __getitem__(self, key: str) -> Any:
        return self.raw[key]

    @property
    def category_keys(self) -> list[str]:
        return [c["key"] for c in self.raw["categories"]]

    @property
    def category_labels(self) -> dict[str, str]:
        return {c["key"]: c["label"] for c in self.raw["categories"]}

    def city(self, code: str) -> tuple[str, dict]:
        """Resolve a city code or alias (case-insensitive) to (canonical code, settings)."""
        wanted = code.strip().upper()
        for canonical, settings in self.raw["cities"].items():
            if wanted == canonical or wanted in [a.upper() for a in settings.get("aliases", [])]:
                return canonical, settings
        known = ", ".join(self.raw["cities"])
        raise ConfigError(f"Unknown city '{code}'. Known cities: {known}.")

    def theme(self, month: str) -> dict:
        try:
            return self.raw["themes"][month.lower()]
        except KeyError:
            raise ConfigError(f"No theme for '{month}'. Add it under 'themes' in the config.") from None


def load_config(path: str | Path | None = None) -> Config:
    default_text = resources.files("plans_pipeline").joinpath("data/config.yaml").read_text(encoding="utf-8")
    data = yaml.safe_load(default_text)
    if path:
        with open(path, encoding="utf-8") as fh:
            data = _deep_merge(data, yaml.safe_load(fh) or {})
    return Config(data)
