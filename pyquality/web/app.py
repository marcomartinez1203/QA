"""
app.py - Interfaz web de PyQuality con Flask
=============================================
Proporciona una interfaz web para analizar proyectos
sin usar la línea de comandos.

Rutas:
    GET  /           - Página principal con formulario
    POST /analyze    - Analiza una ruta del servidor
    GET  /report     - Muestra el último reporte generado
"""
import os
import json
import tempfile
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, jsonify, send_file

from pyquality.config.settings import Settings
from pyquality.core.analyzer import Analyzer
from pyquality.reporter.html_reporter import HtmlReporter
from pyquality.reporter.json_reporter import JsonReporter


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50MB máximo

# Directorio temporal para reportes
REPORTS_DIR = Path(tempfile.gettempdir()) / "pyquality_reports"
REPORTS_DIR.mkdir(exist_ok=True)

# Estado global del último análisis (simplificado para demostración)
_last_result = {}


@app.route("/")
def index():
    """Página principal con el formulario de análisis."""
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Analiza la ruta enviada desde el formulario.
    Retorna JSON con el resultado y la URL del reporte.
    """
    project_path = request.form.get("project_path", "").strip()

    if not project_path:
        return jsonify({"error": "Debes especificar la ruta del proyecto."}), 400

    if not os.path.exists(project_path):
        return jsonify({"error": f"La ruta '{project_path}' no existe."}), 400

    try:
        settings = Settings()
        analyzer = Analyzer(settings)
        result = analyzer.analyze(project_path)

        # Guardar reporte HTML
        output_path = str(REPORTS_DIR / "report")
        reporter = HtmlReporter()
        html_path = reporter.generate(result, output_path)

        json_reporter = JsonReporter()
        json_path = json_reporter.generate(result, output_path)

        summary = result.get_summary()

        return jsonify({
            "success": True,
            "summary": summary,
            "report_url": url_for("view_report"),
            "json_url": url_for("download_json"),
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/report")
def view_report():
    """Sirve el último reporte HTML generado."""
    report_path = REPORTS_DIR / "report.html"
    if not report_path.exists():
        return "No hay ningún reporte generado todavía.", 404
    return send_file(str(report_path), mimetype="text/html")


@app.route("/download/json")
def download_json():
    """Descarga el reporte en formato JSON."""
    json_path = REPORTS_DIR / "report.json"
    if not json_path.exists():
        return "No hay ningún reporte JSON.", 404
    return send_file(str(json_path), as_attachment=True, download_name="pyquality_report.json")


if __name__ == "__main__":
    print("🌐 Iniciando PyQuality Web en http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
