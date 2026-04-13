"""
function_length.py - Regla: Funciones demasiado largas
=======================================================
Detecta funciones que superan el número máximo de líneas configurado.
Funciones largas son un code smell clásico porque hacen el código
difícil de entender, testear y mantener.
"""
import ast
from typing import List

from pyquality.rules.base_rule import BaseRule
from pyquality.core.issue import Issue, Severity, Category


class FunctionLengthRule(BaseRule):
    """
    Detecta funciones que exceden el límite de líneas configurado.

    El umbral está definido en la configuración:
        general.max_function_lines (por defecto: 50)

    Severidad:
    - MEDIUM si supera el límite por menos del 50%
    - HIGH si supera el límite en un 50% o más
    """

    rule_id = "function_length"
    rule_name = "Funciones Demasiado Largas"

    def analyze(self, tree, source: str, filename: str) -> List[Issue]:
        issues = []
        max_lines = self.settings.get("general", "max_function_lines") or 50

        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue

            # Calcular longitud: línea final - línea inicial + 1
            start_line = node.lineno
            end_line = node.end_lineno if hasattr(node, "end_lineno") else node.lineno
            length = end_line - start_line + 1

            if length <= max_lines:
                continue

            # Determinar severidad según cuánto supera el límite
            excess_ratio = length / max_lines
            if excess_ratio >= 1.5:
                severity = Severity.HIGH
            else:
                severity = Severity.MEDIUM

            snippet = self.get_line_snippet(source, start_line)

            issues.append(Issue(
                rule_id=self.rule_id,
                category=Category.CODE_SMELL,
                severity=severity,
                message=(
                    f"La función '{node.name}' tiene {length} líneas "
                    f"(máximo recomendado: {max_lines})."
                ),
                filename=filename,
                line=start_line,
                suggestion=(
                    f"Divide '{node.name}' en funciones más pequeñas "
                    f"con responsabilidades únicas (principio SRP). "
                    f"Considera extraer bloques lógicos en funciones auxiliares."
                ),
                snippet=snippet.strip(),
            ))

        return issues
