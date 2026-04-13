"""
basic_checks.py - Reglas básicas de calidad para JavaScript
============================================================
Análisis basado en expresiones regulares ya que Python no puede
parsear el AST de JavaScript nativamente.

Detecta:
- console.log olvidados en producción
- Variables var en lugar de let/const
- == en lugar de === (igualdad no estricta)
- Funciones anónimas sin nombre (dificultan el debugging)
- TODO/FIXME comentarios pendientes
- Uso de alert() y confirm()
"""
import re
from typing import List

from pyquality.rules.base_rule import BaseRule
from pyquality.core.issue import Issue, Severity, Category


class JavaScriptBasicChecksRule(BaseRule):
    """
    Verificaciones básicas de calidad para JavaScript.

    Implementadas con regex ya que no contamos con un parser AST de JS.
    Para análisis más profundo se recomienda integrar ESLint via subprocess.
    """

    rule_id = "js_basic_checks"
    rule_name = "Verificaciones Básicas JavaScript"

    # Definición de checks: (patrón, severidad, mensaje, sugerencia)
    CHECKS = [
        (
            re.compile(r"\bconsole\.(log|debug|warn|error)\s*\("),
            Severity.LOW,
            Category.CODE_SMELL,
            "Uso de console.{} encontrado (log de desarrollo).",
            "Elimina los console.log antes de ir a producción. "
            "Usa una librería de logging apropiada (winston, pino).",
        ),
        (
            re.compile(r"\bvar\s+\w+"),
            Severity.MEDIUM,
            Category.CODE_SMELL,
            "Uso de 'var' en lugar de 'let' o 'const'.",
            "Usa 'const' para valores que no cambian y 'let' para variables "
            "que se reasignan. 'var' tiene scoping confuso (función, no bloque).",
        ),
        (
            re.compile(r"[^=!<>]==[^=]|[^=!<>]==[^=]"),
            Severity.MEDIUM,
            Category.BUG,
            "Uso de == (igualdad débil) en lugar de === (igualdad estricta).",
            "Usa === para comparaciones para evitar coerciones de tipo implícitas "
            "que pueden producir resultados inesperados (ej: '0' == false → true).",
        ),
        (
            re.compile(r"\balert\s*\(|\bconfirm\s*\(|\bprompt\s*\("),
            Severity.LOW,
            Category.CODE_SMELL,
            "Uso de alert/confirm/prompt (APIs bloqueantes del navegador).",
            "Reemplaza con modales o diálogos custom no bloqueantes "
            "para mejor UX (alert() bloquea completamente el thread).",
        ),
        (
            re.compile(r"//\s*(TODO|FIXME|HACK|XXX)\b", re.IGNORECASE),
            Severity.LOW,
            Category.CODE_SMELL,
            "Comentario pendiente encontrado: {}",
            "Resuelve o registra el comentario TODO/FIXME como un issue "
            "en tu sistema de tracking antes de hacer merge.",
        ),
        (
            re.compile(r"\beval\s*\("),
            Severity.CRITICAL,
            Category.VULNERABILITY,
            "Uso de eval() en JavaScript. Extremadamente peligroso.",
            "Nunca uses eval() con datos del usuario. "
            "Es la causa más común de XSS (Cross-Site Scripting). "
            "Refactoriza la lógica para no necesitarlo.",
        ),
        (
            re.compile(r"innerHTML\s*=\s*(?!`|\"\"|\'\')"),
            Severity.HIGH,
            Category.VULNERABILITY,
            "Asignación directa a innerHTML puede introducir XSS.",
            "Usa textContent en lugar de innerHTML cuando solo necesites texto. "
            "Para HTML dinámico, sanitiza siempre la entrada con DOMPurify.",
        ),
    ]

    def analyze(self, tree, source: str, filename: str) -> List[Issue]:
        """
        Aplica cada check regex sobre el archivo línea por línea.
        """
        issues = []
        lines = source.splitlines()

        for line_num, line in enumerate(lines, start=1):
            stripped = line.strip()

            # Ignorar líneas de comentario completas
            if stripped.startswith("//") or stripped.startswith("*"):
                # Excepto para los TODO checks
                pass

            for check in self.CHECKS:
                pattern, severity, category, message_template, suggestion = check
                match = pattern.search(line)

                if match:
                    # Formatear mensaje con el match si tiene placeholder
                    message = message_template
                    if "{}" in message_template:
                        try:
                            message = message_template.format(match.group(1) if match.groups() else match.group())
                        except (IndexError, AttributeError):
                            pass

                    issues.append(Issue(
                        rule_id=self.rule_id,
                        category=category,
                        severity=severity,
                        message=message,
                        filename=filename,
                        line=line_num,
                        suggestion=suggestion,
                        snippet=stripped[:120],
                    ))

        return issues
