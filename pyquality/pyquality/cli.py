"""
cli.py - Interfaz de línea de comandos de PyQuality
=====================================================
Punto de entrada principal del sistema.
Parsea los argumentos del usuario y orquesta el análisis.

Uso:
    python -m pyquality analyze <ruta> [opciones]
    python -m pyquality analyze ./mi_proyecto --format html --output reporte
    python -m pyquality analyze ./archivo.py --format json
    python -m pyquality analyze ./proyecto --config mi_config.json
"""
import argparse
import sys
import os
from pathlib import Path

from pyquality.config.settings import Settings
from pyquality.core.analyzer import Analyzer


def create_parser() -> argparse.ArgumentParser:
    """
    Crea y configura el parser de argumentos CLI.
    """
    parser = argparse.ArgumentParser(
        prog="pyquality",
        description=(
            "⚡ PyQuality - Sistema de Análisis de Calidad de Software\n"
            "Analiza proyectos Python y JavaScript generando reportes detallados."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python -m pyquality analyze ./mi_proyecto
  python -m pyquality analyze ./mi_proyecto --format html --output reporte
  python -m pyquality analyze ./archivo.py --format json
  python -m pyquality analyze ./proyecto --config mi_config.json --format html
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="Comandos disponibles")

    # Subcomando: analyze
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analiza un proyecto o archivo",
        description="Ejecuta el análisis de calidad sobre el proyecto especificado."
    )

    analyze_parser.add_argument(
        "path",
        type=str,
        help="Ruta al proyecto o archivo a analizar."
    )

    analyze_parser.add_argument(
        "--format", "-f",
        choices=["html", "json", "both"],
        default="html",
        help="Formato del reporte (html, json, o both). Por defecto: html"
    )

    analyze_parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Nombre base del archivo de salida (sin extensión). "
             "Por defecto: 'pyquality_report' en el directorio actual."
    )

    analyze_parser.add_argument(
        "--config", "-c",
        type=str,
        default=None,
        help="Ruta a un archivo de configuración JSON personalizado."
    )

    analyze_parser.add_argument(
        "--open",
        action="store_true",
        default=False,
        help="Abre automáticamente el reporte HTML en el navegador."
    )

    return parser


def cmd_analyze(args) -> int:
    """
    Ejecuta el subcomando 'analyze'.

    Returns:
        Código de salida (0 = éxito, 1 = error, 2 = issues críticos).
    """
    # Configuración
    settings = Settings(custom_config_path=args.config)

    # Validar ruta
    if not os.path.exists(args.path):
        print(f"[ERROR] La ruta '{args.path}' no existe.", file=sys.stderr)
        return 1

    # Ejecutar análisis
    try:
        analyzer = Analyzer(settings)
        result = analyzer.analyze(args.path)
    except Exception as e:
        print(f"[ERROR] Error durante el analisis: {e}", file=sys.stderr)
        return 1

    # Determinar ruta de salida
    output_base = args.output or "pyquality_report"
    output_path = os.path.abspath(output_base)

    # Generar reportes según formato
    generated_files = []
    fmt = args.format

    if fmt in ("html", "both"):
        from pyquality.reporter.html_reporter import HtmlReporter
        reporter = HtmlReporter()
        html_path = reporter.generate(result, output_path)
        generated_files.append(html_path)

    if fmt in ("json", "both"):
        from pyquality.reporter.json_reporter import JsonReporter
        reporter = JsonReporter()
        json_path = reporter.generate(result, output_path)
        generated_files.append(json_path)

    # Abrir reporte HTML si se solicitó
    if args.open and any(f.endswith(".html") for f in generated_files):
        html_file = next(f for f in generated_files if f.endswith(".html"))
        import webbrowser
        webbrowser.open(f"file:///{html_file}")
        print("[*] Abriendo reporte en el navegador...")

    # Código de salida basado en severidad
    summary = result.get_summary()
    if summary["by_severity"]["CRITICAL"] > 0:
        print("\n[WARN] Se encontraron issues CRITICOS. Codigo de salida: 2")
        return 2  # Util para pipelines CI/CD (falla el build)

    return 0


def main() -> None:
    """Punto de entrada principal del CLI."""
    print_banner()
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == "analyze":
        exit_code = cmd_analyze(args)
        sys.exit(exit_code)


def print_banner() -> None:
    """Imprime el banner de bienvenida."""
    banner = (
        "\n"
        "================================================\n"
        "  PyQuality v1.0.0\n"
        "  Sistema de Analisis de Calidad de Software\n"
        "================================================\n"
    )
    print(banner)


if __name__ == "__main__":
    main()
