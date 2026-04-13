"""
cyclomatic_complexity.py - Regla: Complejidad ciclomática
==========================================================
Calcula la complejidad ciclomática de cada función/método.

¿Qué es la complejidad ciclomática?
    Mide el número de caminos independientes a través del código.
    Fue propuesta por Thomas McCabe en 1976.

Fórmula simplificada:
    CC = 1 + número de puntos de decisión

Puntos de decisión en Python:
    if, elif, for, while, except, with, assert,
    operadores booleanos (and, or)

Interpretación:
    1-5  → Simple, fácil de testear
    6-10 → Moderada, manejable
    11+  → Alta, difícil de testear → MEDIUM
    16+  → Muy alta → HIGH
    21+  → Extrema → CRITICAL
"""
import ast
from typing import List

from pyquality.rules.base_rule import BaseRule
from pyquality.core.issue import Issue, Severity, Category


class CyclomaticComplexityRule(BaseRule):
    """
    Calcula y reporta la complejidad ciclomática de funciones.

    El umbral máximo está definido en:
        general.max_complexity (por defecto: 10)
    """

    rule_id = "cyclomatic_complexity"
    rule_name = "Complejidad Ciclomática"

    # Tipos de nodos AST que incrementan la complejidad
    DECISION_NODES = (
        ast.If,
        ast.For,
        ast.While,
        ast.ExceptHandler,
        ast.With,
        ast.Assert,
        ast.comprehension,
    )

    def analyze(self, tree, source: str, filename: str) -> List[Issue]:
        issues = []
        max_complexity = self.settings.get("general", "max_complexity") or 10

        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue

            complexity = self._calculate_complexity(node)

            if complexity <= max_complexity:
                continue

            severity = self._get_severity(complexity)
            snippet = self.get_line_snippet(source, node.lineno)

            issues.append(Issue(
                rule_id=self.rule_id,
                category=Category.COMPLEXITY,
                severity=severity,
                message=(
                    f"La función '{node.name}' tiene una complejidad ciclomática "
                    f"de {complexity} (máximo recomendado: {max_complexity})."
                ),
                filename=filename,
                line=node.lineno,
                suggestion=(
                    f"Refactoriza '{node.name}' reduciendo niveles de anidación. "
                    f"Extrae bloques condicionales complejos a funciones auxiliares. "
                    f"Considera el patrón 'guard clauses' para simplificar la lógica."
                ),
                snippet=snippet.strip(),
            ))

        return issues

    def _calculate_complexity(self, func_node) -> int:
        """
        Calcula la complejidad ciclomática de una función.

        Implementación: cuenta puntos de decisión + 1 (base).
        También cuenta operadores booleanos en condiciones.
        """
        complexity = 1  # Camino base

        for node in ast.walk(func_node):
            # Cada punto de decisión agrega 1
            if isinstance(node, self.DECISION_NODES):
                complexity += 1

            # Los operadores booleanos crean caminos adicionales
            elif isinstance(node, ast.BoolOp):
                # and/or: N-1 donde N es el número de valores
                complexity += len(node.values) - 1

        return complexity

    def _get_severity(self, complexity: int) -> Severity:
        """Mapea el valor de complejidad a un nivel de severidad."""
        if complexity >= 21:
            return Severity.CRITICAL
        elif complexity >= 16:
            return Severity.HIGH
        else:
            return Severity.MEDIUM
