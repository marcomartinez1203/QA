"""
settings.py - Gestión de configuración de PyQuality
=====================================================
Carga la configuración por defecto y permite sobrescribirla
con un archivo personalizado del usuario.
"""
import json
import os
from pathlib import Path


# Ruta al archivo de configuración por defecto
DEFAULT_CONFIG_PATH = Path(__file__).parent / "default_config.json"


class Settings:
    """
    Clase responsable de cargar y proveer la configuración del sistema.

    Soporta configuración por defecto y configuración custom del usuario.
    Siguiendo el Principio de Responsabilidad Única (SRP), esta clase
    solo maneja la configuración, no realiza análisis.
    """

    def __init__(self, custom_config_path: str = None):
        self._config = self._load_default()

        if custom_config_path:
            self._merge_custom(custom_config_path)

    def _load_default(self) -> dict:
        """Carga la configuración por defecto incluida con el paquete."""
        with open(DEFAULT_CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)

    def _merge_custom(self, path: str) -> None:
        """
        Combina la configuración personalizada sobre la por defecto.
        Las claves del usuario sobrescriben las por defecto.
        """
        if not os.path.exists(path):
            print(f"[WARN] Archivo de configuracion no encontrado: {path}")
            return

        with open(path, "r", encoding="utf-8") as f:
            custom = json.load(f)

        # Merge profundo para no perder claves anidadas
        self._deep_merge(self._config, custom)

    def _deep_merge(self, base: dict, override: dict) -> None:
        """Mezcla recursivamente dos diccionarios."""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value

    def get(self, *keys, default=None):
        """
        Accede a un valor de configuración usando una cadena de claves.

        Ejemplo:
            settings.get("general", "max_function_lines")  -> 50
        """
        current = self._config
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return default
        return current

    def get_enabled_rules(self, language: str) -> list:
        """Retorna la lista de reglas habilitadas para un lenguaje."""
        return self._config.get("enabled_rules", {}).get(language, [])

    def get_ignore_patterns(self) -> list:
        """Retorna los patrones de archivos/directorios a ignorar."""
        return self._config.get("ignore_patterns", [])

    @property
    def raw(self) -> dict:
        """Retorna la configuración completa como diccionario."""
        return self._config
