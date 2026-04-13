"""
Proyecto de ejemplo para demostrar PyQuality.
Este archivo contiene INTENCIONALMENTE varios problemas de calidad
que el sistema detectará y reportará.

Problemas incluidos:
- Variables no usadas
- Funciones demasiado largas
- Mala nomenclatura (camelCase en funciones Python)
- Alta complejidad ciclomática
- Vulnerabilidades de seguridad (eval, credenciales hardcodeadas)
- Código duplicado
"""
import os
import subprocess

# === PROBLEMA: Credencial hardcodeada ===
DB_PASSWORD = "admin123"
API_SECRET_KEY = "my-super-secret-api-key-2024"


# === PROBLEMA: Nomenclatura incorrecta (camelCase en lugar de snake_case) ===
def calculateUserScore(userName, userAge, userCity):
    """Esta función usa camelCase, violando PEP 8."""

    # === PROBLEMA: Variable no usada ===
    unused_result = 42
    temp_value = "esto nunca se usa"

    score = 0
    if userAge > 18:
        score += 10
    if userAge > 65:
        score += 5
    if userName.startswith("A"):
        score += 2
    if userCity == "Bogotá":
        score += 15
    elif userCity == "Medellín":
        score += 12
    elif userCity == "Cali":
        score += 10

    return score


# === PROBLEMA: Función extremadamente larga (>50 líneas) ===
def process_all_data(data):
    """
    Esta función hace demasiadas cosas a la vez.
    Viola el principio de responsabilidad única (SRP).
    """
    results = []
    errors = []
    total = 0
    count = 0
    average = 0
    max_val = None
    min_val = None

    # Validar datos
    if data is None:
        return None
    if not isinstance(data, list):
        return None
    if len(data) == 0:
        return []

    # Procesar cada elemento
    for item in data:
        if item is None:
            errors.append("Item nulo encontrado")
            continue
        if not isinstance(item, (int, float)):
            errors.append(f"Tipo inválido: {type(item)}")
            continue

        total += item
        count += 1
        results.append(item)

        if max_val is None or item > max_val:
            max_val = item
        if min_val is None or item < min_val:
            min_val = item

    # Calcular promedio
    if count > 0:
        average = total / count
    else:
        average = 0

    # Filtrar outliers
    filtered = []
    for item in results:
        if max_val and min_val:
            range_val = max_val - min_val
            if range_val > 0:
                normalized = (item - min_val) / range_val
                if normalized > 0.1 and normalized < 0.9:
                    filtered.append(item)
            else:
                filtered.append(item)

    # Generar reporte de texto
    report = f"Total: {total}\n"
    report += f"Count: {count}\n"
    report += f"Average: {average}\n"
    report += f"Max: {max_val}\n"
    report += f"Min: {min_val}\n"
    report += f"Errors: {len(errors)}\n"
    report += f"Filtered: {len(filtered)}\n"

    # Imprimir reporte
    print(report)

    return {"results": results, "filtered": filtered, "average": average, "errors": errors}


# === PROBLEMA: Alta complejidad ciclomática ===
def validateForm(firstName, lastName, email, age, country, phone, zipCode):
    """Esta función tiene demasiados caminos de decisión."""
    errors = []

    if not firstName:
        errors.append("Nombre requerido")
    elif len(firstName) < 2:
        errors.append("Nombre muy corto")
    elif len(firstName) > 50:
        errors.append("Nombre muy largo")

    if not lastName:
        errors.append("Apellido requerido")
    elif len(lastName) < 2:
        errors.append("Apellido muy corto")

    if not email:
        errors.append("Email requerido")
    elif "@" not in email:
        errors.append("Email inválido")
    elif "." not in email.split("@")[1]:
        errors.append("Dominio inválido")

    if age is None:
        errors.append("Edad requerida")
    elif not isinstance(age, int):
        errors.append("Edad debe ser número")
    elif age < 0 or age > 150:
        errors.append("Edad fuera de rango")
    elif age < 18:
        errors.append("Debe ser mayor de edad")

    if country not in ["CO", "MX", "AR", "PE", "CL"]:
        errors.append("País no soportado")

    if phone and not phone.startswith("+"):
        errors.append("Teléfono debe incluir código de país")

    if zipCode and len(zipCode) not in [5, 6]:
        errors.append("Código postal inválido")

    return errors if errors else None


# === PROBLEMA: Uso peligroso de eval() ===
def ejecutar_formula(formula_usuario):
    """
    Ejecuta una fórmula matemática ingresada por el usuario.
    PROBLEMA: Esto es una vulnerabilidad de seguridad crítica.
    """
    resultado = eval(formula_usuario)  # VULNERABILIDAD: inyección de código
    return resultado


# === PROBLEMA: subprocess con shell=True ===
def limpiar_directorio(directorio):
    """Limpia un directorio con shell=True (peligroso)."""
    comando = f"rm -rf {directorio}"
    subprocess.run(comando, shell=True)  # VULNERABILIDAD: inyección de comandos


# === PROBLEMA: Código duplicado ===
def calcular_descuento_cliente_vip(precio_original, años_cliente):
    precio = precio_original
    if años_cliente >= 5:
        precio = precio * 0.8
    if precio_original > 1000:
        precio = precio * 0.95
    impuesto = precio * 0.19
    total = precio + impuesto
    costo_envio = 15000
    total_final = total + costo_envio
    return round(total_final, 2)


def calcular_descuento_cliente_normal(precio_original, años_cliente):
    # DUPLICADO: misma lógica que la función anterior
    precio = precio_original
    if años_cliente >= 5:
        precio = precio * 0.8
    if precio_original > 1000:
        precio = precio * 0.95
    impuesto = precio * 0.19
    total = precio + impuesto
    costo_envio = 15000
    total_final = total + costo_envio
    return round(total_final, 2)


# === Clase con nomenclatura incorrecta ===
class userManager:  # PROBLEMA: debería ser UserManager (PascalCase)
    """Clase con nombre en minúsculas, violando PEP 8."""

    def __init__(self):
        self.users = []

    def AddUser(self, user):  # PROBLEMA: camelCase en método
        self.users.append(user)

    def GetAllUsers(self):  # PROBLEMA: camelCase en método
        return self.users
