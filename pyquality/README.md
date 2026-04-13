# PyQuality - Sistema de Análisis de Calidad de Software

> Sistema modular de análisis estático de código similar a SonarQube, diseñado para proyectos académicos y medianos. Soporta **Python** y **JavaScript**.

---

## Características

| Feature | Descripción |
|---------|-------------|
| 🔍 Análisis estático AST | Parsing del árbol sintáctico de Python |
| 🐛 Detección de bugs | Variables no usadas, errores de sintaxis |
| 🔐 Vulnerabilidades | eval(), exec(), shell=True, credenciales hardcodeadas |
| 📏 Complejidad ciclomática | Cálculo por función con umbrales configurables |
| 👃 Code smells | Funciones largas, código duplicado, mala nomenclatura |
| ⚡ JavaScript | Análisis basado en regex (console.log, var, ==, eval, XSS) |
| 🏆 Quality Score | Puntuación de calidad 0-100 |
| 📊 Reporte HTML | Interactivo con filtros, oscuro, auto-contenido |
| 📄 Reporte JSON | Para integración con CI/CD |
| 🌐 Interfaz Web | opcional con Flask |
| 🔗 Pre-commit hook | Integración con Git |

---

## Instalación

### Requisitos
- Python 3.8+
- pip

### Setup

```bash
cd pyquality

# Instalar dependencias (solo Flask para la web)
pip install -r requirements.txt

# Opcional: instalar como paquete
pip install -e .
```

---

## Uso - CLI

### Comando principal

```bash
python -m pyquality analyze <ruta> [opciones]
```

### Ejemplos

```bash
# Analizar un proyecto y generar reporte HTML (por defecto)
python -m pyquality analyze ./mi_proyecto

# Generar reporte JSON para CI/CD
python -m pyquality analyze ./mi_proyecto --format json --output resultado

# Generar ambos formatos y abrir en el navegador
python -m pyquality analyze ./mi_proyecto --format both --open

# Usar configuración personalizada
python -m pyquality analyze ./mi_proyecto --config mi_config.json --format html

# Analizar un archivo individual
python -m pyquality analyze ./src/main.py
```

### Opciones

| Opción | Descripción | Por defecto |
|--------|-------------|-------------|
| `path` | Ruta del proyecto o archivo | (requerido) |
| `--format, -f` | Formato: `html`, `json`, `both` | `html` |
| `--output, -o` | Nombre base del archivo de salida | `pyquality_report` |
| `--config, -c` | Ruta a config JSON personalizada | (ninguna) |
| `--open` | Abre el HTML en el navegador automáticamente | `False` |

### Códigos de salida (CI/CD)

| Código | Significado |
|--------|-------------|
| `0` | Análisis exitoso, sin issues críticos |
| `1` | Error al ejecutar el análisis |
| `2` | Issues CRÍTICOS encontrados (útil para bloquear pipelines) |

---

## Uso - Interfaz Web

```bash
cd web
python app.py
# Abre http://localhost:5000
```

---

## Configuración Personalizada

Crea un archivo `mi_config.json` para sobrescribir los valores por defecto:

```json
{
  "general": {
    "max_function_lines": 30,
    "max_complexity": 8,
    "duplicate_min_lines": 4
  },
  "enabled_rules": {
    "python": ["unused_variables", "security", "cyclomatic_complexity"],
    "javascript": ["basic_checks"]
  },
  "ignore_patterns": ["tests/", "migrations/", "*.min.js"]
}
```

```bash
python -m pyquality analyze ./proyecto --config mi_config.json
```

---

## Reglas Disponibles

### Python

| Regla | ID | Detecta |
|-------|----|---------|
| Variables no usadas | `unused_variables` | Variables asignadas pero nunca usadas |
| Funciones largas | `function_length` | Funciones > max_function_lines |
| Nomenclatura | `naming_conventions` | Violaciones de PEP 8 (snake_case, PascalCase) |
| Complejidad ciclomática | `cyclomatic_complexity` | CC > max_complexity |
| Código duplicado | `duplicate_code` | Bloques repetidos (hashing) |
| Seguridad | `security` | eval(), exec(), shell=True, credenciales hardcodeadas, pickle |

### JavaScript

| Regla | ID | Detecta |
|-------|----|---------|
| Verificaciones básicas | `basic_checks` | console.log, var, ==, eval, innerHTML, alert, TODO/FIXME |

---

## Estructura del Proyecto

```
pyquality/
├── pyquality/              # Paquete principal
│   ├── cli.py              # CLI (punto de entrada)
│   ├── __main__.py         # python -m pyquality
│   ├── core/
│   │   ├── analyzer.py     # Orquestador del análisis
│   │   ├── issue.py        # Modelo de datos Issue
│   │   └── project_loader.py  # Descubrimiento de archivos
│   ├── rules/
│   │   ├── base_rule.py    # Clase abstracta BaseRule
│   │   ├── python/         # 6 reglas Python (AST)
│   │   └── javascript/     # Reglas JS (regex)
│   ├── reporter/
│   │   ├── html_reporter.py  # Reporte HTML interactivo
│   │   └── json_reporter.py  # Reporte JSON
│   └── config/
│       ├── settings.py       # Gestión de configuración
│       └── default_config.json
├── web/
│   ├── app.py              # Flask web app
│   └── templates/index.html
├── examples/
│   └── sample_project/     # Código de ejemplo con problemas
├── hooks/
│   └── pre-commit          # Hook de Git
├── requirements.txt
└── setup.py
```

---

## Ejemplo de Reporte

```
================================================
  PyQuality v1.0.0
  Sistema de Analisis de Calidad de Software
================================================

[*] Escaneando proyecto: examples/sample_project
[*] Archivos encontrados: 2

[OK] Analisis completado en 0.02s
[*] Issues encontrados: 53
[*] Score de calidad: 50.3/100

[OK] Reporte HTML generado: examples/pyquality_report.html
[OK] Reporte JSON generado: examples/pyquality_report.json

[WARN] Se encontraron issues CRITICOS. Codigo de salida: 2
```

---

## Integración con Git (Pre-commit Hook)

```bash
# Copiar el hook
copy hooks\pre-commit .git\hooks\pre-commit

# En Linux/Mac: dar permisos
chmod +x .git/hooks/pre-commit
```

A partir de entonces, cada `git commit` ejecutará PyQuality automáticamente.
Si hay issues CRÍTICOS, el commit será rechazado con un mensaje explicativo.

---

## Agregar una Nueva Regla (Extensibilidad)

1. Crea el archivo en `pyquality/rules/python/mi_nueva_regla.py`
2. Hereda de `BaseRule` e implementa `analyze()`
3. Registra la regla en `core/analyzer.py`
4. Habilítala en `config/default_config.json`

```python
from pyquality.rules.base_rule import BaseRule
from pyquality.core.issue import Issue, Severity, Category

class MiNuevaRegla(BaseRule):
    rule_id = "mi_regla"

    def analyze(self, tree, source, filename):
        issues = []
        # Tu lógica aquí...
        return issues
```

---

## Diseño SOLID

| Principio | Aplicación |
|-----------|-----------|
| **SRP** | Cada módulo tiene una sola responsabilidad |
| **OCP** | Nuevas reglas sin modificar el Analyzer |
| **LSP** | Todos los reporters son intercambiables |
| **ISP** | BaseRule define la interfaz mínima necesaria |
| **DIP** | Analyzer depende de abstracciones, no implementaciones |

---

*PyQuality v1.0.0 - Proyecto académico de análisis de calidad de software*
