"""
base_rule.py - Clase base abstracta para todas las reglas
==========================================================
Define el contrato que cada regla debe cumplir.
Aplicando el Principio de Abierto/Cerrado (OCP): el sistema está
abierto para extensión (nuevas reglas) pero cerrado para modificación.
"""
from abc import ABC, abstractmethod
from typing import List

from pyquality.core.issue import Issue
from pyquality.config.settings import Settings


class BaseRule(ABC):
    """
    Clase base para todas las reglas de análisis de calidad.

    Para agregar una nueva regla:
    1. Crear una nueva clase que herede de BaseRule.
    2. Implementar el método `analyze()`.
    3. Registrarla en el diccionario correspondiente del analyzer.

    Esto cumple con el Principio de Abierto/Cerrado (OCP).
    """

    # Identificador único de la regla (debe ser sobrescrito)
    rule_id: str = "base_rule"

    # Nombre legible para el reporte
    rule_name: str = "Regla Base"

    def __init__(self, settings: Settings):
        """
        Args:
            settings: Objeto Settings con la configuración actual del sistema.
                      Permite que cada regla lea sus umbrales configurables.
        """
        self.settings = settings

    @abstractmethod
    def analyze(self, tree, source: str, filename: str) -> List[Issue]:
        """
        Ejecuta el análisis sobre el código fuente.

        Args:
            tree:     AST parseado del código (puede ser None para lenguajes
                      que no soporten AST).
            source:   Código fuente completo como string.
            filename: Ruta relativa del archivo analizado.

        Returns:
            Lista de Issue encontrados. Lista vacía si no hay problemas.
        """
        pass

    def get_source_lines(self, source: str) -> List[str]:
        """Utilidad: divide el código fuente en líneas."""
        return source.splitlines()

    def get_line_snippet(self, source: str, line_number: int, context: int = 0) -> str:
        """
        Extrae un fragmento del código alrededor de una línea.

        Args:
            source:      Código fuente completo.
            line_number: Número de línea (1-indexed).
            context:     Líneas de contexto arriba y abajo.

        Returns:
            Fragmento de código como string.
        """
        lines = source.splitlines()
        start = max(0, line_number - 1 - context)
        end = min(len(lines), line_number + context)
        return "\n".join(lines[start:end])
