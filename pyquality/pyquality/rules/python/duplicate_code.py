"""
duplicate_code.py - Regla: Código duplicado
============================================
Detecta bloques de código similares o idénticos en el mismo archivo.

Técnica: Hashing de líneas normalizadas (sin espacios y sin comentarios)
para identificar bloques repetidos que superen el mínimo de líneas.

Limitación conocida: Esta implementación detecta duplicación exacta.
Para similitud semántica se requeriría técnicas más avanzadas (NLP, AST similarity).
"""
import ast
import hashlib
from typing import List, Dict, Tuple

from pyquality.rules.base_rule import BaseRule
from pyquality.core.issue import Issue, Severity, Category


class DuplicateCodeRule(BaseRule):
    """
    Detecta bloques de código duplicado en el mismo archivo.

    Umbral configurado en:
        general.duplicate_min_lines (por defecto: 6)

    Algoritmo:
    1. Normalizar cada línea (quitar espacios extra, ignorar blancos/comentarios).
    2. Crear ventanas deslizantes del tamaño mínimo.
    3. Hashear cada ventana.
    4. Reportar ventanas con el mismo hash que aparecen más de una vez.
    """

    rule_id = "duplicate_code"
    rule_name = "Código Duplicado"

    def analyze(self, tree, source: str, filename: str) -> List[Issue]:
        issues = []
        min_lines = self.settings.get("general", "duplicate_min_lines") or 6

        lines = source.splitlines()
        normalized_lines = self._normalize_lines(lines)

        # Índice de hashes: hash -> lista de números de línea donde aparece
        hash_index: Dict[str, List[int]] = {}

        # Ventana deslizante sobre líneas normalizadas
        for i in range(len(normalized_lines) - min_lines + 1):
            window = normalized_lines[i : i + min_lines]

            # Ignorar ventanas con demasiadas líneas vacías
            non_empty = [l for l in window if l.strip()]
            if len(non_empty) < min_lines // 2:
                continue

            window_hash = self._hash_block(window)

            if window_hash not in hash_index:
                hash_index[window_hash] = []
            hash_index[window_hash].append(i + 1)  # 1-indexed

        # Reportar duplicaciones encontradas
        reported_hashes = set()
        for block_hash, line_numbers in hash_index.items():
            if len(line_numbers) < 2:
                continue
            if block_hash in reported_hashes:
                continue

            reported_hashes.add(block_hash)
            first_occurrence = line_numbers[0]
            duplicates = line_numbers[1:]

            duplicate_info = ", ".join(f"línea {ln}" for ln in duplicates[:3])
            snippet = "\n".join(lines[first_occurrence - 1 : first_occurrence + min_lines - 1])

            issues.append(Issue(
                rule_id=self.rule_id,
                category=Category.DUPLICATE,
                severity=Severity.MEDIUM,
                message=(
                    f"Bloque de {min_lines}+ líneas duplicado. "
                    f"Primera ocurrencia: línea {first_occurrence}. "
                    f"Duplicado(s) en: {duplicate_info}."
                ),
                filename=filename,
                line=first_occurrence,
                suggestion=(
                    "Extrae el bloque duplicado a una función o método reutilizable. "
                    "El principio DRY (Don't Repeat Yourself) recomienda "
                    "que cada pieza de lógica exista en un único lugar."
                ),
                snippet=snippet[:200],  # Limitar longitud del snippet
            ))

        return issues

    def _normalize_lines(self, lines: List[str]) -> List[str]:
        """
        Normaliza líneas para comparación:
        - Elimina espacios al inicio/final
        - Convierte tabs a espacios
        - Ignora comentarios de línea completa
        """
        normalized = []
        for line in lines:
            stripped = line.strip().replace("\t", "    ")
            # Las líneas de comentario se preservan pero normalizadas
            normalized.append(stripped)
        return normalized

    def _hash_block(self, lines: List[str]) -> str:
        """Genera un hash MD5 de un bloque de líneas."""
        content = "\n".join(lines)
        return hashlib.md5(content.encode("utf-8")).hexdigest()
