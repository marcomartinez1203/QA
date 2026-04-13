"""
html_reporter.py - Generador de reporte HTML interactivo
=========================================================
Genera un reporte HTML completo y visualmente atractivo similar a SonarQube.
El reporte es auto-contenido (CSS y JS embebidos) sin dependencias externas.
"""
import os
import html
from pathlib import Path
from datetime import datetime

from pyquality.reporter.base_reporter import BaseReporter
from pyquality.core.analyzer import AnalysisResult
from pyquality.core.issue import Severity, Category


class HtmlReporter(BaseReporter):
    """
    Genera un reporte HTML interactivo y auto-contenido.

    Características:
    - Score de calidad con indicador visual tipo gauge/círculo
    - Tabla de issues con filtros por severidad y categoría
    - Estadísticas por archivo
    - Diseño responsive y moderno
    - Sin dependencias externas (todo embebido)
    """

    def generate(self, result: AnalysisResult, output_path: str) -> str:
        """Genera el archivo HTML del reporte."""
        output_path = str(Path(output_path).with_suffix(".html"))
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

        html_content = self._build_html(result)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        print(f"[OK] Reporte HTML generado: {output_path}")
        return output_path

    def _build_html(self, result: AnalysisResult) -> str:
        """Construye el HTML completo del reporte."""
        summary = result.get_summary()
        score = summary["quality_score"]
        score_color = self._get_score_color(score)
        score_grade = self._get_score_grade(score)

        # Agrupar issues por archivo
        files_issues = {}
        for issue in result.issues:
            if issue.filename not in files_issues:
                files_issues[issue.filename] = []
            files_issues[issue.filename].append(issue)

        issues_rows = self._build_issues_rows(result.issues)
        files_summary_rows = self._build_files_summary(files_issues)
        stats_cards = self._build_stats_cards(summary)

        return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PyQuality - Reporte de Calidad de Software</title>
    <style>
        {self._get_css()}
    </style>
</head>
<body>
    <!-- HEADER -->
    <header class="header">
        <div class="header-inner">
            <div class="logo">
                <span class="logo-icon">⚡</span>
                <span class="logo-text">PyQuality</span>
                <span class="logo-version">v1.0</span>
            </div>
            <div class="header-meta">
                <span>📁 {html.escape(summary['project_path'])}</span>
                <span>🕒 {summary['timestamp']}</span>
                <span>⏱️ {summary['duration_seconds']}s</span>
            </div>
        </div>
    </header>

    <main class="container">

        <!-- SCORE PRINCIPAL -->
        <section class="score-section">
            <div class="score-card">
                <div class="score-circle" style="--score-color: {score_color}; --score: {score}">
                    <svg class="score-svg" viewBox="0 0 120 120">
                        <circle class="score-bg" cx="60" cy="60" r="54" />
                        <circle class="score-fg" cx="60" cy="60" r="54"
                            stroke="{score_color}"
                            stroke-dasharray="{(score / 100) * 339:.0f} 339" />
                    </svg>
                    <div class="score-value">
                        <span class="score-number" style="color:{score_color}">{score:.0f}</span>
                        <span class="score-label">/ 100</span>
                    </div>
                </div>
                <div class="score-info">
                    <div class="score-grade" style="color:{score_color}">{score_grade}</div>
                    <div class="score-desc">Score de Calidad</div>
                    <div class="score-details">
                        {summary['total_files']} archivos · {summary['total_issues']} issues
                    </div>
                </div>
            </div>

            <!-- TARJETAS DE ESTADÍSTICAS -->
            <div class="stats-grid">
                {stats_cards}
            </div>
        </section>

        <!-- LENGUAJES -->
        <section class="section">
            <h2 class="section-title">📦 Archivos por Lenguaje</h2>
            <div class="lang-grid">
                {self._build_language_cards(summary['files_by_language'])}
            </div>
        </section>

        <!-- ISSUES - TABLA CON FILTROS -->
        <section class="section">
            <h2 class="section-title">🔍 Issues Encontrados
                <span class="badge-count">{summary['total_issues']}</span>
            </h2>

            <!-- Filtros -->
            <div class="filters">
                <button class="filter-btn active" data-filter="all" onclick="filterIssues('all', this)">
                    Todos ({summary['total_issues']})
                </button>
                <button class="filter-btn critical" data-filter="CRITICAL" onclick="filterIssues('CRITICAL', this)">
                    🚨 Crítico ({summary['by_severity']['CRITICAL']})
                </button>
                <button class="filter-btn high" data-filter="HIGH" onclick="filterIssues('HIGH', this)">
                    🔴 Alto ({summary['by_severity']['HIGH']})
                </button>
                <button class="filter-btn medium" data-filter="MEDIUM" onclick="filterIssues('MEDIUM', this)">
                    🟠 Medio ({summary['by_severity']['MEDIUM']})
                </button>
                <button class="filter-btn low" data-filter="LOW" onclick="filterIssues('LOW', this)">
                    🟡 Bajo ({summary['by_severity']['LOW']})
                </button>
            </div>

            <!-- Tabla -->
            <div class="table-wrapper">
                <table class="issues-table" id="issues-table">
                    <thead>
                        <tr>
                            <th>Severidad</th>
                            <th>Categoría</th>
                            <th>Archivo</th>
                            <th>Línea</th>
                            <th>Descripción</th>
                            <th>Sugerencia</th>
                        </tr>
                    </thead>
                    <tbody>
                        {issues_rows}
                    </tbody>
                </table>
                {'' if result.issues else '<div class="empty-state">✅ ¡No se encontraron issues! Código excelente.</div>'}
            </div>
        </section>

        <!-- RESUMEN POR ARCHIVO -->
        <section class="section">
            <h2 class="section-title">📄 Resumen por Archivo</h2>
            <div class="table-wrapper">
                <table class="issues-table">
                    <thead>
                        <tr>
                            <th>Archivo</th>
                            <th>Issues</th>
                            <th>Crítico</th>
                            <th>Alto</th>
                            <th>Medio</th>
                            <th>Bajo</th>
                            <th>Estado</th>
                        </tr>
                    </thead>
                    <tbody>
                        {files_summary_rows}
                    </tbody>
                </table>
            </div>
        </section>

        <!-- ARCHIVOS ANALIZADOS -->
        <section class="section">
            <h2 class="section-title">📋 Archivos Analizados</h2>
            <div class="files-grid">
                {self._build_files_list(result.files_analyzed)}
            </div>
        </section>

    </main>

    <!-- FOOTER -->
    <footer class="footer">
        <p>
            Generado por <strong>PyQuality v1.0</strong> · 
            {summary['timestamp']} ·
            Análisis completado en {summary['duration_seconds']}s
        </p>
    </footer>

    <script>
        {self._get_js()}
    </script>
</body>
</html>"""

    def _build_stats_cards(self, summary: dict) -> str:
        """Genera las tarjetas de estadísticas por severidad."""
        by_sev = summary['by_severity']
        cards = [
            ("CRITICAL", "🚨", by_sev['CRITICAL'], "#7c3aed", "Críticos"),
            ("HIGH", "🔴", by_sev['HIGH'], "#ef4444", "Altos"),
            ("MEDIUM", "🟠", by_sev['MEDIUM'], "#f97316", "Medios"),
            ("LOW", "🟡", by_sev['LOW'], "#f59e0b", "Bajos"),
        ]
        html_parts = []
        for sev_id, icon, count, color, label in cards:
            html_parts.append(f"""
            <div class="stat-card" style="--card-color: {color}">
                <div class="stat-icon">{icon}</div>
                <div class="stat-count" style="color:{color}">{count}</div>
                <div class="stat-label">{label}</div>
            </div>""")
        return "\n".join(html_parts)

    def _build_issues_rows(self, issues) -> str:
        """Genera las filas HTML de la tabla de issues."""
        if not issues:
            return ""

        rows = []
        for issue in sorted(issues, key=lambda i: list(Severity)[::-1].index(i.severity) if i.severity in list(Severity) else 999):
            sev_color = issue.severity.color()
            sev_emoji = issue.severity.emoji()
            snippet_html = ""
            if issue.snippet:
                escaped = html.escape(issue.snippet[:100])
                snippet_html = f'<code class="snippet">{escaped}</code>'

            rows.append(f"""
            <tr class="issue-row" data-severity="{issue.severity.value}">
                <td>
                    <span class="severity-badge" style="background:{sev_color}20; color:{sev_color}; border:1px solid {sev_color}40">
                        {sev_emoji} {issue.severity.value}
                    </span>
                </td>
                <td><span class="category-tag">{html.escape(issue.category.value)}</span></td>
                <td class="filename">{html.escape(issue.filename)}</td>
                <td class="line-num">{issue.line or '—'}</td>
                <td>
                    <div class="issue-message">{html.escape(issue.message)}</div>
                    {snippet_html}
                </td>
                <td class="suggestion">{html.escape(issue.suggestion)}</td>
            </tr>""")
        return "\n".join(rows)

    def _build_files_summary(self, files_issues: dict) -> str:
        """Genera filas del resumen por archivo."""
        rows = []
        for filename, issues in sorted(files_issues.items()):
            counts = {s: 0 for s in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]}
            for issue in issues:
                counts[issue.severity.value] = counts.get(issue.severity.value, 0) + 1

            total = len(issues)
            if counts["CRITICAL"] > 0:
                status = '<span class="status-badge status-critical">⛔ Crítico</span>'
            elif counts["HIGH"] > 0:
                status = '<span class="status-badge status-high">❌ Con Problemas</span>'
            elif counts["MEDIUM"] > 0:
                status = '<span class="status-badge status-medium">⚠️ Revisar</span>'
            else:
                status = '<span class="status-badge status-low">ℹ️ Menor</span>'

            rows.append(f"""
            <tr>
                <td class="filename">{html.escape(filename)}</td>
                <td><strong>{total}</strong></td>
                <td style="color:#7c3aed">{counts['CRITICAL']}</td>
                <td style="color:#ef4444">{counts['HIGH']}</td>
                <td style="color:#f97316">{counts['MEDIUM']}</td>
                <td style="color:#f59e0b">{counts['LOW']}</td>
                <td>{status}</td>
            </tr>""")
        return "\n".join(rows)

    def _build_language_cards(self, files_by_language: dict) -> str:
        """Genera tarjetas de lenguaje."""
        icons = {"python": "🐍", "javascript": "⚡"}
        colors = {"python": "#3b82f6", "javascript": "#f59e0b"}
        parts = []
        for lang, count in files_by_language.items():
            icon = icons.get(lang, "📄")
            color = colors.get(lang, "#64748b")
            parts.append(f"""
            <div class="lang-card" style="border-left: 4px solid {color}">
                <span class="lang-icon">{icon}</span>
                <span class="lang-name">{lang.title()}</span>
                <span class="lang-count" style="color:{color}">{count} archivos</span>
            </div>""")
        return "\n".join(parts)

    def _build_files_list(self, files: list) -> str:
        """Genera la lista de archivos analizados."""
        parts = []
        for filepath in files:
            ext = Path(filepath).suffix.lower()
            icon = "🐍" if ext == ".py" else ("⚡" if ext in (".js", ".ts") else "📄")
            parts.append(f'<div class="file-item">{icon} {html.escape(filepath)}</div>')
        return "\n".join(parts)

    def _get_score_color(self, score: float) -> str:
        """Retorna el color según el score."""
        if score >= 80:
            return "#10b981"  # Verde
        elif score >= 60:
            return "#f59e0b"  # Amarillo
        elif score >= 40:
            return "#f97316"  # Naranja
        else:
            return "#ef4444"  # Rojo

    def _get_score_grade(self, score: float) -> str:
        """Retorna la calificación textual del score."""
        if score >= 90:
            return "🏆 Excelente"
        elif score >= 80:
            return "✅ Bueno"
        elif score >= 60:
            return "⚠️ Regular"
        elif score >= 40:
            return "❌ Deficiente"
        else:
            return "🚨 Crítico"

    def _get_css(self) -> str:
        """Retorna el CSS completo del reporte."""
        return """
        :root {
            --bg: #0f172a;
            --surface: #1e293b;
            --surface2: #273548;
            --border: #334155;
            --text: #e2e8f0;
            --text-muted: #94a3b8;
            --accent: #6366f1;
            --radius: 12px;
        }
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
            background: var(--bg);
            color: var(--text);
            line-height: 1.6;
            min-height: 100vh;
        }
        /* HEADER */
        .header {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border-bottom: 1px solid var(--border);
            padding: 16px 0;
            position: sticky;
            top: 0;
            z-index: 100;
            box-shadow: 0 4px 20px rgba(0,0,0,0.4);
        }
        .header-inner {
            max-width: 1400px;
            margin: 0 auto;
            padding: 0 24px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 12px;
        }
        .logo { display: flex; align-items: center; gap: 10px; }
        .logo-icon { font-size: 28px; }
        .logo-text { font-size: 22px; font-weight: 800; color: #fff; letter-spacing: -0.5px; }
        .logo-version {
            background: var(--accent);
            color: white;
            font-size: 11px;
            padding: 2px 8px;
            border-radius: 20px;
            font-weight: 600;
        }
        .header-meta {
            display: flex;
            gap: 20px;
            color: var(--text-muted);
            font-size: 13px;
            flex-wrap: wrap;
        }
        /* CONTAINER */
        .container { max-width: 1400px; margin: 0 auto; padding: 32px 24px; }

        /* SCORE SECTION */
        .score-section {
            display: grid;
            grid-template-columns: auto 1fr;
            gap: 24px;
            margin-bottom: 32px;
            align-items: start;
        }
        .score-card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 28px 32px;
            display: flex;
            align-items: center;
            gap: 28px;
        }
        .score-circle {
            position: relative;
            width: 120px;
            height: 120px;
            flex-shrink: 0;
        }
        .score-svg {
            width: 100%;
            height: 100%;
            transform: rotate(-90deg);
        }
        .score-bg { fill: none; stroke: #1e3a5f; stroke-width: 10; }
        .score-fg {
            fill: none;
            stroke-width: 10;
            stroke-linecap: round;
            transition: stroke-dasharray 1s ease;
        }
        .score-value {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            text-align: center;
        }
        .score-number { font-size: 30px; font-weight: 800; display: block; }
        .score-label { font-size: 12px; color: var(--text-muted); }
        .score-grade { font-size: 22px; font-weight: 700; margin-bottom: 4px; }
        .score-desc { color: var(--text-muted); font-size: 14px; }
        .score-details { color: var(--text-muted); font-size: 13px; margin-top: 8px; }

        /* STATS GRID */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 16px;
        }
        .stat-card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 20px;
            text-align: center;
            border-top: 3px solid var(--card-color, #6366f1);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        .stat-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 24px rgba(0,0,0,0.3);
        }
        .stat-icon { font-size: 24px; margin-bottom: 8px; }
        .stat-count { font-size: 32px; font-weight: 800; margin-bottom: 4px; }
        .stat-label { color: var(--text-muted); font-size: 13px; }

        /* SECTION */
        .section { margin-bottom: 32px; }
        .section-title {
            font-size: 20px;
            font-weight: 700;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 10px;
            color: var(--text);
        }
        .badge-count {
            background: var(--accent);
            color: white;
            font-size: 13px;
            padding: 2px 10px;
            border-radius: 20px;
            font-weight: 600;
        }

        /* FILTERS */
        .filters {
            display: flex;
            gap: 8px;
            margin-bottom: 16px;
            flex-wrap: wrap;
        }
        .filter-btn {
            padding: 8px 16px;
            border-radius: 8px;
            border: 1px solid var(--border);
            background: var(--surface);
            color: var(--text-muted);
            cursor: pointer;
            font-size: 13px;
            font-weight: 500;
            transition: all 0.2s ease;
        }
        .filter-btn:hover, .filter-btn.active {
            background: var(--accent);
            border-color: var(--accent);
            color: white;
        }
        .filter-btn.critical.active { background: #7c3aed; border-color: #7c3aed; }
        .filter-btn.high.active { background: #ef4444; border-color: #ef4444; }
        .filter-btn.medium.active { background: #f97316; border-color: #f97316; }
        .filter-btn.low.active { background: #f59e0b; border-color: #f59e0b; }

        /* TABLE */
        .table-wrapper {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            overflow: hidden;
        }
        .issues-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }
        .issues-table thead tr {
            background: var(--surface2);
            border-bottom: 2px solid var(--border);
        }
        .issues-table th {
            padding: 12px 16px;
            text-align: left;
            color: var(--text-muted);
            font-weight: 600;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        .issues-table td {
            padding: 12px 16px;
            border-bottom: 1px solid var(--border);
            vertical-align: top;
        }
        .issues-table tr:last-child td { border-bottom: none; }
        .issues-table tbody tr:hover { background: var(--surface2); }
        .issue-row.hidden { display: none; }

        /* BADGES */
        .severity-badge {
            display: inline-block;
            padding: 3px 10px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 700;
            white-space: nowrap;
        }
        .category-tag {
            background: rgba(99, 102, 241, 0.15);
            color: #818cf8;
            padding: 3px 10px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 500;
            white-space: nowrap;
        }
        .filename { color: #60a5fa; font-family: 'Consolas', monospace; font-size: 12px; }
        .line-num {
            color: var(--text-muted);
            font-family: monospace;
            font-weight: 600;
            text-align: center;
        }
        .issue-message { color: var(--text); margin-bottom: 4px; }
        .snippet {
            display: block;
            background: #0f172a;
            padding: 6px 10px;
            border-radius: 6px;
            font-size: 11px;
            color: #94a3b8;
            font-family: 'Consolas', monospace;
            margin-top: 6px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            max-width: 300px;
        }
        .suggestion { color: var(--text-muted); font-size: 12px; max-width: 250px; }

        /* STATUS BADGES */
        .status-badge {
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 600;
            white-space: nowrap;
        }
        .status-critical { background: rgba(124,58,237,0.15); color: #a78bfa; }
        .status-high { background: rgba(239,68,68,0.15); color: #f87171; }
        .status-medium { background: rgba(249,115,22,0.15); color: #fb923c; }
        .status-low { background: rgba(245,158,11,0.15); color: #fbbf24; }

        /* LANGUAGE CARDS */
        .lang-grid { display: flex; gap: 12px; flex-wrap: wrap; }
        .lang-card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 16px 20px;
            display: flex;
            align-items: center;
            gap: 12px;
            min-width: 160px;
        }
        .lang-icon { font-size: 24px; }
        .lang-name { font-weight: 600; }
        .lang-count { font-weight: 700; margin-left: auto; }

        /* FILES GRID */
        .files-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 8px;
        }
        .file-item {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 10px 14px;
            font-family: monospace;
            font-size: 12px;
            color: #60a5fa;
        }

        /* EMPTY STATE */
        .empty-state {
            text-align: center;
            padding: 48px;
            color: #10b981;
            font-size: 18px;
            font-weight: 600;
        }

        /* FOOTER */
        .footer {
            text-align: center;
            padding: 24px;
            color: var(--text-muted);
            font-size: 13px;
            border-top: 1px solid var(--border);
            margin-top: 32px;
        }

        /* RESPONSIVE */
        @media (max-width: 768px) {
            .score-section { grid-template-columns: 1fr; }
            .stats-grid { grid-template-columns: repeat(2, 1fr); }
            .score-card { flex-direction: column; text-align: center; }
            .issues-table { font-size: 11px; }
            .suggestion { display: none; }
        }
        """

    def _get_js(self) -> str:
        """Retorna el JavaScript del reporte."""
        return """
        function filterIssues(severity, btn) {
            // Actualizar botones activos
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Filtrar filas
            document.querySelectorAll('.issue-row').forEach(row => {
                if (severity === 'all' || row.dataset.severity === severity) {
                    row.classList.remove('hidden');
                } else {
                    row.classList.add('hidden');
                }
            });
        }

        // Animar el score al cargar
        document.addEventListener('DOMContentLoaded', () => {
            const cards = document.querySelectorAll('.stat-card');
            cards.forEach((card, i) => {
                card.style.opacity = '0';
                card.style.transform = 'translateY(20px)';
                setTimeout(() => {
                    card.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
                    card.style.opacity = '1';
                    card.style.transform = 'translateY(0)';
                }, i * 100);
            });
        });
        """
