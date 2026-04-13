"""
analyzer.py - Orquestador principal del análisis de calidad
============================================================
Coordina la carga del proyecto, la aplicación de reglas y
el cálculo del score de calidad. Es el punto de entrada del análisis.

Principio de diseño: Alta cohesión, bajo acoplamiento.
El Analyzer no conoce los detalles de las reglas ni de los reportes.
"""
import ast
import time
from pathlib import Path
from typing import List, Dict, Any

from pyquality.core.issue import Issue, Severity
from pyquality.core.project_loader import ProjectLoader
from pyquality.config.settings import Settings

# Importar reglas de Python
from pyquality.rules.python.unused_variables import UnusedVariablesRule
from pyquality.rules.python.function_length import FunctionLengthRule
from pyquality.rules.python.naming_conventions import NamingConventionsRule
from pyquality.rules.python.cyclomatic_complexity import CyclomaticComplexityRule
from pyquality.rules.python.duplicate_code import DuplicateCodeRule
from pyquality.rules.python.security import SecurityRule

# Importar reglas de JavaScript
from pyquality.rules.javascript.basic_checks import JavaScriptBasicChecksRule


# Registro de reglas disponibles por lenguaje
PYTHON_RULES = {
    "unused_variables": UnusedVariablesRule,
    "function_length": FunctionLengthRule,
    "naming_conventions": NamingConventionsRule,
    "cyclomatic_complexity": CyclomaticComplexityRule,
    "duplicate_code": DuplicateCodeRule,
    "security": SecurityRule,
}

JAVASCRIPT_RULES = {
    "basic_checks": JavaScriptBasicChecksRule,
}


class AnalysisResult:
    """
    Contiene los resultados completos de un análisis.

    Agrupa: issues encontrados, estadísticas por archivo,
    score de calidad y metadatos del análisis.
    """

    def __init__(self):
        self.issues: List[Issue] = []
        self.files_analyzed: List[str] = []
        self.files_by_language: Dict[str, int] = {}
        self.score: float = 100.0
        self.duration_seconds: float = 0.0
        self.project_path: str = ""
        self.timestamp: str = ""

    def add_issue(self, issue: Issue) -> None:
        self.issues.append(issue)

    def get_issues_by_severity(self, severity: Severity) -> List[Issue]:
        return [i for i in self.issues if i.severity == severity]

    def get_issues_by_file(self, filename: str) -> List[Issue]:
        return [i for i in self.issues if i.filename == filename]

    def get_summary(self) -> Dict[str, Any]:
        """Genera un resumen ejecutivo de los resultados."""
        return {
            "project_path": self.project_path,
            "total_files": len(self.files_analyzed),
            "files_by_language": self.files_by_language,
            "total_issues": len(self.issues),
            "by_severity": {
                "CRITICAL": len(self.get_issues_by_severity(Severity.CRITICAL)),
                "HIGH": len(self.get_issues_by_severity(Severity.HIGH)),
                "MEDIUM": len(self.get_issues_by_severity(Severity.MEDIUM)),
                "LOW": len(self.get_issues_by_severity(Severity.LOW)),
            },
            "quality_score": round(self.score, 1),
            "duration_seconds": round(self.duration_seconds, 2),
            "timestamp": self.timestamp,
        }


class Analyzer:
    """
    Orquestador principal del análisis de calidad.

    Responsabilidades:
    - Descubrir archivos del proyecto usando ProjectLoader.
    - Instanciar y aplicar las reglas habilitadas.
    - Calcular el score de calidad resultante.
    - Retornar un AnalysisResult con todos los hallazgos.

    No depende de los detalles de implementación de las reglas
    ni del formato de los reportes (principio de inversión de dependencias).
    """

    def __init__(self, settings: Settings):
        self.settings = settings

    def analyze(self, project_path: str) -> AnalysisResult:
        """
        Ejecuta el análisis completo del proyecto.

        Args:
            project_path: Ruta al directorio o archivo a analizar.

        Returns:
            AnalysisResult con todos los issues y estadísticas.
        """
        from datetime import datetime

        start_time = time.time()
        result = AnalysisResult()
        result.project_path = project_path
        result.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # --- 1. Descubrir archivos ---
        loader = ProjectLoader(
            root_path=project_path,
            ignore_patterns=self.settings.get_ignore_patterns()
        )

        print(f"\n[*] Escaneando proyecto: {project_path}")
        files = loader.discover_files()

        if not files:
            print("⚠️  No se encontraron archivos de código soportados.")
            return result

        print(f"[*] Archivos encontrados: {len(files)}")

        # Conteo por lenguaje
        for _, lang in files:
            result.files_by_language[lang] = result.files_by_language.get(lang, 0) + 1

        # --- 2. Analizar cada archivo ---
        for filepath, language in files:
            rel_path = loader.get_relative_path(filepath)
            result.files_analyzed.append(rel_path)

            try:
                source = loader.load_source(filepath)
                issues = self._analyze_file(source, rel_path, language)
                for issue in issues:
                    result.add_issue(issue)

            except Exception as e:
                print(f"  [WARN] Error analizando {rel_path}: {e}")

        # --- 3. Calcular score de calidad ---
        result.score = self._calculate_score(result)
        result.duration_seconds = time.time() - start_time

        summary = result.get_summary()
        print(f"\n[OK] Analisis completado en {result.duration_seconds:.2f}s")
        print(f"[*] Issues encontrados: {summary['total_issues']}")
        print(f"[*] Score de calidad: {result.score:.1f}/100")

        return result

    def _analyze_file(self, source: str, filename: str, language: str) -> List[Issue]:
        """
        Aplica todas las reglas habilitadas a un archivo específico.

        Para Python, parsea el AST primero.
        Para JavaScript, usa análisis basado en expresiones regulares.
        """
        issues = []
        enabled_rule_ids = self.settings.get_enabled_rules(language)

        if language == "python":
            issues.extend(
                self._analyze_python_file(source, filename, enabled_rule_ids)
            )
        elif language == "javascript":
            issues.extend(
                self._analyze_javascript_file(source, filename, enabled_rule_ids)
            )

        return issues

    def _analyze_python_file(
        self, source: str, filename: str, enabled_rules: List[str]
    ) -> List[Issue]:
        """Parsea el AST de Python y aplica las reglas habilitadas."""
        issues = []

        # Parsear el árbol sintáctico abstracto
        try:
            tree = ast.parse(source, filename=filename)
        except SyntaxError as e:
            # Si hay error de sintaxis, reportarlo como issue crítico
            from pyquality.core.issue import Category
            issues.append(Issue(
                rule_id="syntax_error",
                category=Category.BUG,
                severity=Severity.CRITICAL,
                message=f"Error de sintaxis: {e.msg}",
                filename=filename,
                line=e.lineno,
                suggestion="Corrige el error de sintaxis antes de continuar.",
            ))
            return issues

        # Aplicar cada regla habilitada
        for rule_id, rule_class in PYTHON_RULES.items():
            if rule_id not in enabled_rules:
                continue
            try:
                rule = rule_class(self.settings)
                found = rule.analyze(tree, source, filename)
                issues.extend(found)
            except Exception as e:
                print(f"    [WARN] Regla '{rule_id}' fallo en {filename}: {e}")

        return issues

    def _analyze_javascript_file(
        self, source: str, filename: str, enabled_rules: List[str]
    ) -> List[Issue]:
        """Aplica las reglas de JavaScript (basadas en regex)."""
        issues = []

        for rule_id, rule_class in JAVASCRIPT_RULES.items():
            if rule_id not in enabled_rules:
                continue
            try:
                rule = rule_class(self.settings)
                found = rule.analyze(None, source, filename)
                issues.extend(found)
            except Exception as e:
                print(f"    [WARN] Regla JS '{rule_id}' fallo en {filename}: {e}")

        return issues

    def _calculate_score(self, result: AnalysisResult) -> float:
        """
        Calcula el score de calidad de 0 a 100.

        Algoritmo:
        - Empieza en 100 puntos.
        - Cada issue descuenta puntos según su severidad y el número de archivos.
        - La penalización se normaliza para que proyectos pequeños
          no sean castigados desproporcionadamente.

        Pesos por severidad:
        - CRITICAL: 10 puntos
        - HIGH:      5 puntos
        - MEDIUM:    2 puntos
        - LOW:       1 punto
        """
        if not result.files_analyzed:
            return 100.0

        weights = self.settings.get("severity_weights") or {
            "CRITICAL": 10, "HIGH": 5, "MEDIUM": 2, "LOW": 1
        }

        total_penalty = 0.0
        for issue in result.issues:
            total_penalty += weights.get(issue.severity.value, 1)

        # Normalizamos la penalización por número de archivos y líneas
        # Factor de escala: ~100 puntos de penalización = score 0
        num_files = max(len(result.files_analyzed), 1)
        normalized_penalty = total_penalty / (num_files * 1.5)

        score = max(0.0, 100.0 - normalized_penalty)
        return round(score, 1)
