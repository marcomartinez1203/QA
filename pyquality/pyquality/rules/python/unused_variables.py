"""
unused_variables.py - Regla: Variables no utilizadas
=====================================================
Detecta variables que son asignadas pero nunca se utilizan
en el scope donde fueron declaradas.

Técnica: Visita el AST buscando asignaciones (ast.Assign, ast.AnnAssign)
y compara contra los nombres usados en el resto del árbol.
"""
import ast
from typing import List, Set

from pyquality.rules.base_rule import BaseRule
from pyquality.core.issue import Issue, Severity, Category


class UnusedVariablesRule(BaseRule):
    """
    Detecta variables asignadas pero no utilizadas.

    Se excluyen:
    - Variables que comienzan con _ (convención Python para ignorar)
    - __dunder__ variables (especiales de Python)
    - Variables de loop que son ignoradas intencionalmente
    """

    rule_id = "unused_variables"
    rule_name = "Variables No Utilizadas"

    def analyze(self, tree, source: str, filename: str) -> List[Issue]:
        issues = []

        # Analizar cada función por separado (scope local)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                issues.extend(self._check_function(node, source, filename))

        return issues

    def _check_function(
        self, func_node: ast.FunctionDef, source: str, filename: str
    ) -> List[Issue]:
        """Analiza las variables locales de una función."""
        issues = []

        # Recolectar todos los nombres asignados localmente
        assigned: dict = {}  # nombre -> número de línea
        for node in ast.walk(func_node):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        name = target.id
                        if not self._should_ignore(name):
                            assigned[name] = node.lineno

            elif isinstance(node, ast.AnnAssign):
                if isinstance(node.target, ast.Name) and node.value is not None:
                    name = node.target.id
                    if not self._should_ignore(name):
                        assigned[name] = node.lineno

        # Recolectar todos los nombres "usados" (cargados, no asignados)
        used: Set[str] = set()
        for node in ast.walk(func_node):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                used.add(node.id)

        # Encontrar asignadas pero no usadas
        for name, line in assigned.items():
            if name not in used:
                snippet = self.get_line_snippet(source, line)
                issues.append(Issue(
                    rule_id=self.rule_id,
                    category=Category.CODE_SMELL,
                    severity=Severity.LOW,
                    message=(
                        f"La variable '{name}' en la función "
                        f"'{func_node.name}' es asignada pero nunca utilizada."
                    ),
                    filename=filename,
                    line=line,
                    suggestion=(
                        f"Elimina la variable '{name}' si no la necesitas, "
                        f"o usa '_' como prefijo si es intencional (ej: _{name})."
                    ),
                    snippet=snippet.strip(),
                ))

        return issues

    def _should_ignore(self, name: str) -> bool:
        """Retorna True si la variable debe ser ignorada como 'no usada'."""
        return (
            name.startswith("_")      # _var o __var: intencional
            or name.startswith("__")  # dunders
            or name in ("self", "cls")
        )
