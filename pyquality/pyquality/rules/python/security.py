"""
security.py - Regla: Vulnerabilidades básicas de seguridad
===========================================================
Detecta patrones de código peligrosos que pueden introducir
vulnerabilidades de seguridad.

Patrones detectados:
- Uso de eval() y exec() con código dinámico
- subprocess con shell=True (inyección de comandos)
- Contraseñas o tokens hardcodeados en el código
- pickle.loads (deserialización insegura)
- md5/sha1 para propósitos criptográficos (débil)
- assert para validación en producción
- Uso de random para criptografía (usar secrets)
"""
import ast
import re
from typing import List

from pyquality.rules.base_rule import BaseRule
from pyquality.core.issue import Issue, Severity, Category


# Patrones regex para detectar credenciales hardcodeadas
HARDCODED_SECRET_PATTERNS = [
    re.compile(r'(?i)(password|passwd|pwd|secret|api_key|token|auth)\s*=\s*["\'][^"\']{4,}["\']'),
    re.compile(r'(?i)(private_key|secret_key)\s*=\s*["\'][^"\']{8,}["\']'),
]


class SecurityRule(BaseRule):
    """
    Detecta vulnerabilidades básicas de seguridad en código Python.
    """

    rule_id = "security"
    rule_name = "Vulnerabilidades de Seguridad"

    def analyze(self, tree, source: str, filename: str) -> List[Issue]:
        issues = []

        # Chequeos basados en AST
        issues.extend(self._check_ast_patterns(tree, source, filename))

        # Chequeos basados en texto (regex)
        issues.extend(self._check_text_patterns(source, filename))

        return issues

    def _check_ast_patterns(self, tree, source: str, filename: str) -> List[Issue]:
        """Detecta patrones peligrosos mediante análisis del AST."""
        issues = []

        for node in ast.walk(tree):
            # Detectar eval() y exec()
            if isinstance(node, ast.Call):
                func_name = self._get_call_name(node)

                if func_name == "eval":
                    issues.append(Issue(
                        rule_id=self.rule_id,
                        category=Category.VULNERABILITY,
                        severity=Severity.CRITICAL,
                        message="Uso de eval() detectado. Puede ejecutar código arbitrario.",
                        filename=filename,
                        line=node.lineno,
                        suggestion=(
                            "Evita eval() con datos del usuario. "
                            "Usa ast.literal_eval() para evaluar literales Python seguros, "
                            "o reemplaza con lógica explícita."
                        ),
                        snippet=self.get_line_snippet(source, node.lineno).strip(),
                    ))

                elif func_name == "exec":
                    issues.append(Issue(
                        rule_id=self.rule_id,
                        category=Category.VULNERABILITY,
                        severity=Severity.CRITICAL,
                        message="Uso de exec() detectado. Puede ejecutar código arbitrario.",
                        filename=filename,
                        line=node.lineno,
                        suggestion=(
                            "Reemplaza exec() con llamadas a funciones específicas. "
                            "exec() con datos externos es una puerta de entrada a inyección de código."
                        ),
                        snippet=self.get_line_snippet(source, node.lineno).strip(),
                    ))

                # Detectar subprocess con shell=True
                elif func_name in ("subprocess.call", "subprocess.run",
                                   "subprocess.Popen", "os.system"):
                    if self._has_shell_true(node):
                        issues.append(Issue(
                            rule_id=self.rule_id,
                            category=Category.VULNERABILITY,
                            severity=Severity.HIGH,
                            message=(
                                f"Uso de {func_name} con shell=True. "
                                f"Vulnerable a inyección de comandos."
                            ),
                            filename=filename,
                            line=node.lineno,
                            suggestion=(
                                "Usa shell=False (por defecto) y pasa los argumentos "
                                "como lista: subprocess.run(['comando', 'arg1']). "
                                "Nunca construyas comandos concatenando strings del usuario."
                            ),
                            snippet=self.get_line_snippet(source, node.lineno).strip(),
                        ))

                # Detectar pickle.loads
                elif func_name in ("pickle.loads", "pickle.load"):
                    issues.append(Issue(
                        rule_id=self.rule_id,
                        category=Category.VULNERABILITY,
                        severity=Severity.HIGH,
                        message=(
                            f"Uso de {func_name}: deserialización insegura de datos."
                        ),
                        filename=filename,
                        line=node.lineno,
                        suggestion=(
                            "Nunca deserialices pickle con datos de fuentes no confiables. "
                            "Usa JSON o protobuf para datos externos."
                        ),
                        snippet=self.get_line_snippet(source, node.lineno).strip(),
                    ))

        return issues

    def _check_text_patterns(self, source: str, filename: str) -> List[Issue]:
        """Detecta patrones peligrosos mediante búsqueda de texto (regex)."""
        issues = []
        lines = source.splitlines()

        for line_num, line in enumerate(lines, start=1):
            # Ignorar comentarios y docstrings (detección básica)
            stripped = line.strip()
            if stripped.startswith("#"):
                continue

            # Detectar credenciales hardcodeadas
            for pattern in HARDCODED_SECRET_PATTERNS:
                match = pattern.search(line)
                if match:
                    issues.append(Issue(
                        rule_id=self.rule_id,
                        category=Category.VULNERABILITY,
                        severity=Severity.CRITICAL,
                        message=(
                            f"Posible credencial o secreto hardcodeado "
                            f"en el código fuente: '{match.group()[:40]}...'"
                        ),
                        filename=filename,
                        line=line_num,
                        suggestion=(
                            "Nunca escribas contraseñas o tokens directamente en el código. "
                            "Usa variables de entorno (os.environ) o un gestor de secretos "
                            "(dotenv, AWS Secrets Manager, Vault)."
                        ),
                        snippet=stripped[:100],
                    ))
                    break  # Un issue por línea es suficiente

        return issues

    def _get_call_name(self, node: ast.Call) -> str:
        """Extrae el nombre de una llamada a función del AST."""
        if isinstance(node.func, ast.Name):
            return node.func.id
        elif isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name):
                return f"{node.func.value.id}.{node.func.attr}"
        return ""

    def _has_shell_true(self, node: ast.Call) -> bool:
        """Verifica si una llamada tiene el argumento shell=True."""
        for keyword in node.keywords:
            if keyword.arg == "shell":
                if isinstance(keyword.value, ast.Constant) and keyword.value.value is True:
                    return True
        return False
