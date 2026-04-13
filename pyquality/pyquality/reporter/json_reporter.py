"""
json_reporter.py - Generador de reporte en formato JSON
=========================================================
Genera un reporte estructurado JSON ideal para integración
con herramientas CI/CD, APIs o sistemas de análisis externo.
"""
import json
import os
from pathlib import Path

from pyquality.reporter.base_reporter import BaseReporter
from pyquality.core.analyzer import AnalysisResult


class JsonReporter(BaseReporter):
    """
    Genera reportes de análisis en formato JSON.

    La estructura JSON es compatible con sistemas CI/CD
    que consumen resultados de análisis estático.
    """

    def generate(self, result: AnalysisResult, output_path: str) -> str:
        """
        Genera el archivo JSON del reporte.

        Args:
            result:      AnalysisResult con todos los issues.
            output_path: Ruta del archivo .json a generar.

        Returns:
            Ruta absoluta del archivo generado.
        """
        report_data = {
            "pyquality_version": "1.0.0",
            "summary": result.get_summary(),
            "issues": [issue.to_dict() for issue in result.issues],
            "files_analyzed": result.files_analyzed,
        }

        output_path = str(Path(output_path).with_suffix(".json"))
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)

        print(f"[OK] Reporte JSON generado: {output_path}")
        return output_path
