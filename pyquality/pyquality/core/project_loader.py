"""
project_loader.py - Carga y escaneo de archivos del proyecto
=============================================================
Responsable de descubrir los archivos de código fuente a analizar,
respetando los patrones de exclusión configurados.
"""
import os
import fnmatch
from pathlib import Path
from typing import List, Tuple


# Extensiones de archivo soportadas y su lenguaje asociado
SUPPORTED_EXTENSIONS = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "javascript",
    ".tsx": "javascript",
}


class ProjectLoader:
    """
    Descubre y carga los archivos de código fuente de un proyecto.

    Recorre el árbol de directorios desde la raíz del proyecto,
    filtrando archivos ignorados según la configuración.
    """

    def __init__(self, root_path: str, ignore_patterns: List[str] = None):
        """
        Args:
            root_path:       Ruta raíz del proyecto a analizar.
            ignore_patterns: Lista de patrones glob a ignorar (ej: ["__pycache__", "*.pyc"]).
        """
        self.root_path = Path(root_path).resolve()
        self.ignore_patterns = ignore_patterns or []

    def discover_files(self) -> List[Tuple[str, str]]:
        """
        Escanea el proyecto y retorna archivos soportados.

        Returns:
            Lista de tuplas (ruta_absoluta, lenguaje).
            Ejemplo: [("/proyecto/main.py", "python"), ...]
        """
        if not self.root_path.exists():
            raise FileNotFoundError(
                f"La ruta del proyecto no existe: {self.root_path}"
            )

        discovered = []

        # Si es un archivo individual, analizarlo directamente
        if self.root_path.is_file():
            lang = SUPPORTED_EXTENSIONS.get(self.root_path.suffix.lower())
            if lang:
                discovered.append((str(self.root_path), lang))
            return discovered

        # Recorrer árbol de directorios
        for dirpath, dirnames, filenames in os.walk(self.root_path):
            # Filtrar subdirectorios ignorados (modifica in-place para evitar descender)
            dirnames[:] = [
                d for d in dirnames
                if not self._should_ignore(d)
            ]

            for filename in filenames:
                if self._should_ignore(filename):
                    continue

                filepath = os.path.join(dirpath, filename)
                ext = Path(filename).suffix.lower()
                lang = SUPPORTED_EXTENSIONS.get(ext)

                if lang:
                    discovered.append((filepath, lang))

        return sorted(discovered)  # Orden consistente

    def _should_ignore(self, name: str) -> bool:
        """
        Determina si un archivo o directorio debe ser ignorado.

        Compara el nombre contra todos los patrones glob configurados.
        """
        for pattern in self.ignore_patterns:
            if fnmatch.fnmatch(name, pattern):
                return True
        return False

    def load_source(self, filepath: str) -> str:
        """
        Lee el contenido de un archivo de código fuente.

        Args:
            filepath: Ruta absoluta del archivo.

        Returns:
            Contenido del archivo como string.

        Raises:
            UnicodeDecodeError si el archivo no puede leerse como texto.
        """
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            return f.read()

    def get_relative_path(self, filepath: str) -> str:
        """Retorna la ruta relativa al root del proyecto para display."""
        try:
            return str(Path(filepath).relative_to(self.root_path))
        except ValueError:
            return filepath
