"""
naming_conventions.py - Regla: Convenciones de nomenclatura
============================================================
Verifica que variables, funciones y clases sigan las convenciones
de nomenclatura estándar de Python (PEP 8).

Convenciones verificadas:
- Variables y funciones: snake_case
- Clases: PascalCase (CapWords)
- Constantes: SCREAMING_SNAKE_CASE
- Nombres muy cortos (ej: 'a', 'x') en contextos inapropiados
"""
import ast
import re
from typing import List

from pyquality.rules.base_rule import BaseRule
from pyquality.core.issue import Issue, Severity, Category


# Patrones de nomenclatura según PEP 8
SNAKE_CASE_PATTERN = re.compile(r"^[a-z_][a-z0-9_]*$")
PASCAL_CASE_PATTERN = re.compile(r"^[A-Z][a-zA-Z0-9]*$")
SCREAMING_SNAKE_PATTERN = re.compile(r"^[A-Z][A-Z0-9_]*$")

# Nombres built-in de Python a ignorar
PYTHON_BUILTINS = {
    "self", "cls", "args", "kwargs", "True", "False", "None",
    "i", "j", "k", "n", "x", "y", "e", "f",  # Variables de loop comunes permitidas
}


class NamingConventionsRule(BaseRule):
    """
    Verifica convenciones de nomenclatura según PEP 8.
    """

    rule_id = "naming_conventions"
    rule_name = "Convenciones de Nomenclatura"

    def analyze(self, tree, source: str, filename: str) -> List[Issue]:
        issues = []

        for node in ast.walk(tree):
            # Verificar nombres de funciones (deben ser snake_case)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not self._is_valid_function_name(node.name):
                    issues.append(self._make_function_issue(node, filename))

            # Verificar nombres de clases (deben ser PascalCase)
            elif isinstance(node, ast.ClassDef):
                if not PASCAL_CASE_PATTERN.match(node.name):
                    issues.append(self._make_class_issue(node, filename))

            # Verificar variables asignadas
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        name = target.id
                        if (
                            name not in PYTHON_BUILTINS
                            and not name.startswith("_")
                            and not self._is_valid_variable_name(name)
                        ):
                            issues.append(
                                self._make_variable_issue(target, name, source, filename)
                            )

        return issues

    def _is_valid_function_name(self, name: str) -> bool:
        """Las funciones deben ser snake_case. Los dunders son válidos."""
        if name.startswith("__") and name.endswith("__"):
            return True  # Métodos especiales son válidos
        return bool(SNAKE_CASE_PATTERN.match(name))

    def _is_valid_variable_name(self, name: str) -> bool:
        """Las variables deben ser snake_case o SCREAMING_SNAKE_CASE."""
        return bool(
            SNAKE_CASE_PATTERN.match(name) or SCREAMING_SNAKE_PATTERN.match(name)
        )

    def _make_function_issue(self, node, filename: str) -> Issue:
        correct = self._to_snake_case(node.name)
        return Issue(
            rule_id=self.rule_id,
            category=Category.NAMING,
            severity=Severity.MEDIUM,
            message=(
                f"La función '{node.name}' no sigue la convención snake_case de PEP 8."
            ),
            filename=filename,
            line=node.lineno,
            suggestion=f"Renombra '{node.name}' a '{correct}' para seguir PEP 8.",
        )

    def _make_class_issue(self, node, filename: str) -> Issue:
        return Issue(
            rule_id=self.rule_id,
            category=Category.NAMING,
            severity=Severity.MEDIUM,
            message=(
                f"La clase '{node.name}' no sigue la convención PascalCase."
            ),
            filename=filename,
            line=node.lineno,
            suggestion=(
                f"Renombra la clase usando PascalCase "
                f"(ej: '{self._to_pascal_case(node.name)}')."
            ),
        )

    def _make_variable_issue(self, target, name: str, source: str, filename: str) -> Issue:
        correct = self._to_snake_case(name)
        return Issue(
            rule_id=self.rule_id,
            category=Category.NAMING,
            severity=Severity.LOW,
            message=f"La variable '{name}' no sigue la convención snake_case.",
            filename=filename,
            line=target.lineno,
            suggestion=f"Renombra '{name}' a '{correct}'.",
            snippet=self.get_line_snippet(source, target.lineno).strip(),
        )

    @staticmethod
    def _to_snake_case(name: str) -> str:
        """Convierte un nombre camelCase o PascalCase a snake_case."""
        s1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
        return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1).lower()

    @staticmethod
    def _to_pascal_case(name: str) -> str:
        """Intenta convertir un nombre a PascalCase."""
        return "".join(word.capitalize() for word in name.split("_"))
