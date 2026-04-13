"""
base_reporter.py - Clase base para generadores de reporte
==========================================================
Define la interfaz que todos los reporters deben implementar.
"""
from abc import ABC, abstractmethod
from pyquality.core.analyzer import AnalysisResult


class BaseReporter(ABC):
    """
    Clase base abstracta para los generadores de reporte.

    Cada reporter recibe un AnalysisResult y lo serializa
    en el formato correspondiente.
    """

    @abstractmethod
    def generate(self, result: AnalysisResult, output_path: str) -> str:
        """
        Genera el reporte y lo guarda en output_path.

        Args:
            result:      Resultado completo del análisis.
            output_path: Ruta donde guardar el archivo generado.

        Returns:
            Ruta absoluta del archivo generado.
        """
        pass
