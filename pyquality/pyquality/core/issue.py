"""
issue.py - Modelo de datos para problemas detectados
=====================================================
Define las estructuras de datos que representan un problema
(issue) encontrado durante el análisis de código.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Severity(Enum):
    """
    Nivel de severidad de un problema encontrado.
    Ordenado de menor a mayor impacto.
    """
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

    def emoji(self) -> str:
        """Retorna un emoji representativo para el nivel."""
        icons = {
            "LOW": "🟡",
            "MEDIUM": "🟠",
            "HIGH": "🔴",
            "CRITICAL": "🚨",
        }
        return icons[self.value]

    def color(self) -> str:
        """Retorna el color HTML asociado al nivel de severidad."""
        colors = {
            "LOW": "#f59e0b",
            "MEDIUM": "#f97316",
            "HIGH": "#ef4444",
            "CRITICAL": "#7c3aed",
        }
        return colors[self.value]


class Category(Enum):
    """Categoría del problema detectado."""
    BUG = "Bug"
    CODE_SMELL = "Code Smell"
    VULNERABILITY = "Vulnerabilidad"
    COMPLEXITY = "Complejidad"
    NAMING = "Nomenclatura"
    DUPLICATE = "Código Duplicado"
    STYLE = "Estilo"


@dataclass
class Issue:
    """
    Representa un problema de calidad encontrado en el código.

    Attributes:
        rule_id:     Identificador único de la regla que lo detectó.
        category:    Categoría del problema (Bug, Code Smell, etc.).
        severity:    Nivel de severidad (LOW, MEDIUM, HIGH, CRITICAL).
        message:     Descripción clara del problema encontrado.
        filename:    Ruta del archivo donde se encontró el problema.
        line:        Número de línea (None si aplica al archivo completo).
        suggestion:  Sugerencia concreta para corregir el problema.
        snippet:     Fragmento de código relacionado (opcional).
    """
    rule_id: str
    category: Category
    severity: Severity
    message: str
    filename: str
    line: Optional[int] = None
    suggestion: str = ""
    snippet: str = ""

    def to_dict(self) -> dict:
        """Convierte el issue a diccionario para serialización JSON."""
        return {
            "rule_id": self.rule_id,
            "category": self.category.value,
            "severity": self.severity.value,
            "message": self.message,
            "filename": self.filename,
            "line": self.line,
            "suggestion": self.suggestion,
            "snippet": self.snippet,
        }

    def __str__(self) -> str:
        location = f":{self.line}" if self.line else ""
        return (
            f"[{self.severity.value}] {self.filename}{location} "
            f"({self.category.value}): {self.message}"
        )
