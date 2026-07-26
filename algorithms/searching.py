"""
DataSort - Algoritmos de Búsqueda (Fase 2)
==========================================
Implementación manual de los cuatro algoritmos requeridos:

  1. Búsqueda Secuencial  → O(n)         — datos NO ordenados
  2. Búsqueda Binaria     → O(log n)     — datos ORDENADOS por el campo buscado
  3. Búsqueda Directa     → O(n · m)     — coincidencia de subcadena (naive)
  4. KMP (Knuth-Morris-Pratt) → O(n + m) — búsqueda avanzada de patrón en texto

Cada función devuelve un diccionario con:
  - 'results'     : lista de registros que coinciden
  - 'comparisons' : número de comparaciones realizadas
  - 'time_ms'     : tiempo de ejecución en milisegundos
  - 'found'       : cantidad de coincidencias
  - 'algorithm'   : nombre del algoritmo usado
  - 'message'     : descripción del resultado
"""

import time
import copy


# ══════════════════════════════════════════════════════════════════════
#  UTILIDAD INTERNA
# ══════════════════════════════════════════════════════════════════════

def _normalize(value) -> str:
    """Convierte cualquier valor a string en minúsculas para comparaciones."""
    return str(value).lower().strip()


def _get_numeric(record: dict, key: str):
    """
    Extrae el valor numérico de un campo del registro.
    Retorna None si el campo no es numérico.
    """
    val = record.get(key)
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


# ══════════════════════════════════════════════════════════════════════
#  1. BÚSQUEDA SECUENCIAL
#     Complejidad: O(n)
#     Uso: localizar registros en datos NO necesariamente ordenados.
#     Puede buscar por código, por rango numérico o por texto parcial
#     en cualquier campo.
# ══════════════════════════════════════════════════════════════════════

def sequential_search(data: list, field: str, value: str,
                      exact: bool = False) -> dict:
    """
    Recorre la lista completa y recopila todos los registros cuyo campo
    indicado coincida con el valor buscado.

    Para campos de texto aplica coincidencia parcial (contiene) por defecto,
    o exacta si exact=True.
    Para campos numéricos (cantidad, precio) convierte y compara por igualdad.

    Args:
        data   : lista de registros a recorrer
        field  : campo del registro a evaluar ('codigo', 'nombre', etc.)
        value  : valor a buscar (siempre string; se convierte internamente)
        exact  : True → igualdad exacta; False → contiene (para texto)

    Returns:
        dict con resultados y métricas
    """
    results     = []
    comparisons = 0
    needle      = _normalize(value)

    start = time.perf_counter()

    for record in data:
        comparisons += 1
        field_val   = _normalize(record.get(field, ""))

        # Comparación según el tipo de búsqueda
        if exact:
            match = (field_val == needle)
        else:
            match = (needle in field_val)   # subcadena

        if match:
            results.append(record)

    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "algorithm":   "Búsqueda Secuencial",
        "field":       field,
        "query":       value,
        "results":     results,
        "found":       len(results),
        "comparisons": comparisons,
        "time_ms":     round(elapsed_ms, 4),
        "message":     (
            f"Secuencial encontró {len(results)} registro(s) en {len(data)} "
            f"con {comparisons:,} comparaciones ({round(elapsed_ms, 4)} ms)."
        ),
    }


def sequential_search_by_range(data: list, field: str,
                                min_val: float, max_val: float) -> dict:
    """
    Búsqueda secuencial por rango numérico en un campo específico.
    Útil para buscar productos en un rango de precio o cantidad.

    Args:
        data    : lista de registros
        field   : campo numérico ('cantidad' o 'precio')
        min_val : límite inferior (inclusive)
        max_val : límite superior (inclusive)

    Returns:
        dict con resultados y métricas
    """
    results     = []
    comparisons = 0

    start = time.perf_counter()

    for record in data:
        num = _get_numeric(record, field)
        if num is None:
            continue
        comparisons += 1
        if min_val <= num <= max_val:
            results.append(record)

    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "algorithm":   "Búsqueda Secuencial por Rango",
        "field":       field,
        "query":       f"{min_val} – {max_val}",
        "results":     results,
        "found":       len(results),
        "comparisons": comparisons,
        "time_ms":     round(elapsed_ms, 4),
        "message":     (
            f"Rango [{min_val} – {max_val}]: {len(results)} registro(s) "
            f"con {comparisons:,} comparaciones ({round(elapsed_ms, 4)} ms)."
        ),
    }


# ══════════════════════════════════════════════════════════════════════
#  2. BÚSQUEDA BINARIA
#     Complejidad: O(log n)
#     REQUISITO: los datos deben estar ordenados por el campo buscado.
#     Divide el espacio de búsqueda a la mitad en cada iteración.
# ══════════════════════════════════════════════════════════════════════

def binary_search(data: list, field: str, value: str) -> dict:
    """
    Búsqueda binaria iterativa sobre una lista ORDENADA por el campo indicado.
    Localiza la primera ocurrencia exacta y luego expande a izquierda/derecha
    para recuperar todos los registros con el mismo valor (duplicados).

    Args:
        data  : lista de registros PREVIAMENTE ORDENADA por 'field'
        field : campo por el que está ordenada la lista y se busca
        value : valor exacto a localizar

    Returns:
        dict con resultados y métricas
    """
    results     = []
    comparisons = 0
    needle      = _normalize(value)
    lo, hi      = 0, len(data) - 1
    found_idx   = -1

    start = time.perf_counter()

    # ── Fase 1: Buscar cualquier ocurrencia del valor ──────────────
    while lo <= hi:
        mid      = (lo + hi) // 2
        mid_val  = _normalize(data[mid].get(field, ""))
        comparisons += 1

        if mid_val == needle:
            found_idx = mid
            break
        elif mid_val < needle:
            lo = mid + 1
        else:
            hi = mid - 1

    # ── Fase 2: Expandir para cubrir todos los duplicados ──────────
    if found_idx != -1:
        # Expandir hacia la izquierda
        left = found_idx
        while left > 0:
            comparisons += 1
            if _normalize(data[left - 1].get(field, "")) == needle:
                left -= 1
            else:
                break

        # Expandir hacia la derecha
        right = found_idx
        while right < len(data) - 1:
            comparisons += 1
            if _normalize(data[right + 1].get(field, "")) == needle:
                right += 1
            else:
                break

        results = data[left : right + 1]

    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "algorithm":   "Búsqueda Binaria",
        "field":       field,
        "query":       value,
        "results":     results,
        "found":       len(results),
        "comparisons": comparisons,
        "time_ms":     round(elapsed_ms, 4),
        "message":     (
            f"Binaria encontró {len(results)} registro(s) en {len(data)} "
            f"con solo {comparisons:,} comparaciones ({round(elapsed_ms, 4)} ms)."
            if results else
            f"Binaria: valor '{value}' no encontrado en {len(data)} registros "
            f"({comparisons:,} comparaciones, {round(elapsed_ms, 4)} ms)."
        ),
    }


def binary_search_numeric(data: list, field: str, value: float) -> dict:
    """
    Búsqueda binaria sobre un campo NUMÉRICO (cantidad o precio).
    Los datos deben estar ordenados por ese campo.

    Args:
        data  : lista de registros ordenada por 'field'
        field : campo numérico ('cantidad' o 'precio')
        value : valor numérico exacto a localizar

    Returns:
        dict con resultados y métricas
    """
    results     = []
    comparisons = 0
    lo, hi      = 0, len(data) - 1
    found_idx   = -1

    start = time.perf_counter()

    while lo <= hi:
        mid     = (lo + hi) // 2
        mid_val = _get_numeric(data[mid], field)
        comparisons += 1

        if mid_val is None:
            lo = mid + 1
            continue

        if mid_val == value:
            found_idx = mid
            break
        elif mid_val < value:
            lo = mid + 1
        else:
            hi = mid - 1

    # Expandir para incluir todos los duplicados
    if found_idx != -1:
        left = found_idx
        while left > 0 and _get_numeric(data[left - 1], field) == value:
            comparisons += 1
            left -= 1

        right = found_idx
        while right < len(data) - 1 and _get_numeric(data[right + 1], field) == value:
            comparisons += 1
            right += 1

        results = data[left : right + 1]

    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "algorithm":   "Búsqueda Binaria Numérica",
        "field":       field,
        "query":       str(value),
        "results":     results,
        "found":       len(results),
        "comparisons": comparisons,
        "time_ms":     round(elapsed_ms, 4),
        "message":     (
            f"Binaria numérica encontró {len(results)} registro(s) con "
            f"{field}={value} en {comparisons:,} comparaciones ({round(elapsed_ms, 4)} ms)."
            if results else
            f"Binaria: valor {value} no encontrado en {len(data)} registros "
            f"({comparisons:,} comparaciones, {round(elapsed_ms, 4)} ms)."
        ),
    }


# ══════════════════════════════════════════════════════════════════════
#  3. BÚSQUEDA DIRECTA DE CADENA (Naive / Fuerza Bruta)
#     Complejidad: O(n · m)  donde n = longitud del texto, m = patrón
#     Busca el patrón deslizándose carácter a carácter por el texto.
#     Se aplica a los campos 'nombre' y 'descripcion' de cada registro.
# ══════════════════════════════════════════════════════════════════════

def direct_string_search(data: list, pattern: str,
                          fields: list = None) -> dict:
    """
    Búsqueda directa (naive) de una subcadena en los campos de texto
    de cada registro. Compara el patrón contra cada posición posible
    del texto carácter a carácter.

    Args:
        data    : lista de registros
        pattern : patrón de texto a buscar
        fields  : campos donde buscar (default: ['nombre', 'descripcion'])

    Returns:
        dict con resultados y métricas, incluyendo posiciones de coincidencia
    """
    if fields is None:
        fields = ["nombre", "descripcion"]

    results        = []
    comparisons    = 0
    total_matches  = 0          # número total de ocurrencias del patrón
    pat            = _normalize(pattern)
    m              = len(pat)

    start = time.perf_counter()

    for record in data:
        record_matched   = False
        match_positions  = []   # posiciones donde se encontró el patrón

        for field in fields:
            text = _normalize(record.get(field, ""))
            n    = len(text)

            # Deslizar el patrón por el texto: posiciones 0 … (n - m)
            for i in range(n - m + 1):
                match = True

                # Comparar carácter por carácter
                for j in range(m):
                    comparisons += 1
                    if text[i + j] != pat[j]:
                        match = False
                        break

                if match:
                    record_matched = True
                    total_matches += 1
                    match_positions.append((field, i))   # campo + posición

        if record_matched:
            enriched = copy.copy(record)
            enriched["_match_positions"] = match_positions
            results.append(enriched)

    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "algorithm":      "Búsqueda Directa de Cadena (Naive)",
        "field":          ", ".join(fields),
        "query":          pattern,
        "results":        results,
        "found":          len(results),
        "total_matches":  total_matches,
        "comparisons":    comparisons,
        "time_ms":        round(elapsed_ms, 4),
        "message":        (
            f"Directa encontró '{pattern}' en {len(results)} registro(s) "
            f"({total_matches} ocurrencia(s) totales) con {comparisons:,} "
            f"comparaciones ({round(elapsed_ms, 4)} ms)."
        ),
    }


# ══════════════════════════════════════════════════════════════════════
#  4. KMP — KNUTH-MORRIS-PRATT
#     Complejidad: O(n + m)
#     Mejora la búsqueda directa evitando retrocesos innecesarios en el
#     texto mediante la tabla de fallos (failure function / LPS array).
#     LPS = Longest Proper Prefix which is also Suffix.
# ══════════════════════════════════════════════════════════════════════

def _build_lps(pattern: str) -> list:
    """
    Construye la tabla LPS (Longest Proper Prefix Suffix) del patrón.

    La tabla LPS[i] indica la longitud del prefijo más largo del patrón
    que también es sufijo de pattern[0…i]. Esta información permite que
    KMP salte posiciones ya verificadas en el texto cuando hay una falla,
    evitando retroceder el puntero del texto.

    Ejemplo para "AABAAB":
      LPS = [0, 1, 0, 1, 2, 3]

    Args:
        pattern : cadena del patrón a precomputar

    Returns:
        lista de enteros con la tabla LPS
    """
    m   = len(pattern)
    lps = [0] * m
    length = 0    # longitud del prefijo-sufijo más largo anterior
    i      = 1    # empieza desde el segundo carácter

    while i < m:
        if pattern[i] == pattern[length]:
            # Coincidencia: extender el prefijo-sufijo
            length += 1
            lps[i]  = length
            i       += 1
        else:
            if length != 0:
                # Retroceder usando la tabla (no retroceder i)
                length = lps[length - 1]
            else:
                # No hay prefijo-sufijo; LPS[i] = 0
                lps[i] = 0
                i      += 1

    return lps


def kmp_search(data: list, pattern: str,
               fields: list = None) -> dict:
    """
    Búsqueda avanzada de cadena usando el algoritmo Knuth-Morris-Pratt (KMP).

    KMP construye primero la tabla LPS del patrón en O(m), luego recorre
    el texto en O(n) sin retroceder el puntero del texto gracias a la
    información de la tabla LPS. El resultado es O(n + m) total,
    significativamente mejor que Naive O(n · m) en patrones repetitivos.

    Args:
        data    : lista de registros
        pattern : patrón a buscar
        fields  : campos de texto donde aplicar la búsqueda

    Returns:
        dict con resultados, posiciones de coincidencia y métricas
    """
    if fields is None:
        fields = ["nombre", "descripcion"]

    results       = []
    comparisons   = 0
    total_matches = 0
    pat           = _normalize(pattern)
    m             = len(pat)

    if m == 0:
        return {
            "algorithm": "KMP (Knuth-Morris-Pratt)",
            "field": ", ".join(fields),
            "query": pattern,
            "results": [], "found": 0, "total_matches": 0,
            "comparisons": 0, "time_ms": 0.0, "lps": [],
            "message": "El patrón de búsqueda está vacío.",
        }

    start = time.perf_counter()

    # ── Fase 1: Construir tabla LPS — O(m) ────────────────────────
    lps = _build_lps(pat)

    # ── Fase 2: Buscar en cada registro — O(n) por campo ──────────
    for record in data:
        record_matched  = False
        match_positions = []

        for field in fields:
            text = _normalize(record.get(field, ""))
            n    = len(text)
            i    = 0   # puntero del texto
            j    = 0   # puntero del patrón

            while i < n:
                comparisons += 1

                if pat[j] == text[i]:
                    i += 1
                    j += 1
                else:
                    if j != 0:
                        # Usar tabla LPS para saltar: no retroceder i
                        j = lps[j - 1]
                    else:
                        i += 1

                if j == m:
                    # Patrón encontrado en posición (i - j)
                    pos = i - j
                    record_matched = True
                    total_matches += 1
                    match_positions.append((field, pos))
                    # Continuar buscando más ocurrencias
                    j = lps[j - 1]

        if record_matched:
            enriched = copy.copy(record)
            enriched["_match_positions"] = match_positions
            results.append(enriched)

    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "algorithm":     "KMP (Knuth-Morris-Pratt)",
        "field":         ", ".join(fields),
        "query":         pattern,
        "results":       results,
        "found":         len(results),
        "total_matches": total_matches,
        "comparisons":   comparisons,
        "time_ms":       round(elapsed_ms, 4),
        "lps":           lps,
        "message":       (
            f"KMP encontró '{pattern}' en {len(results)} registro(s) "
            f"({total_matches} ocurrencia(s)) con {comparisons:,} "
            f"comparaciones ({round(elapsed_ms, 4)} ms). LPS={lps}"
        ),
    }


# ══════════════════════════════════════════════════════════════════════
#  BENCHMARK DE BÚSQUEDA DE CADENA
#  Compara Búsqueda Directa vs KMP sobre los mismos datos y patrón.
# ══════════════════════════════════════════════════════════════════════

def run_search_benchmark(data: list, pattern: str,
                          fields: list = None) -> dict:
    """
    Ejecuta Búsqueda Directa y KMP sobre los mismos datos para comparar
    su rendimiento. Ambos producirán los mismos resultados pero con
    distintas métricas.

    Args:
        data    : lista de registros
        pattern : patrón de búsqueda
        fields  : campos de texto

    Returns:
        dict con resultados de ambos algoritmos y comparativa
    """
    direct = direct_string_search(data, pattern, fields)
    kmp    = kmp_search(data, pattern, fields)

    return {
        "pattern":  pattern,
        "n":        len(data),
        "direct":   {
            "algorithm":   direct["algorithm"],
            "found":       direct["found"],
            "comparisons": direct["comparisons"],
            "time_ms":     direct["time_ms"],
        },
        "kmp": {
            "algorithm":   kmp["algorithm"],
            "found":       kmp["found"],
            "comparisons": kmp["comparisons"],
            "time_ms":     kmp["time_ms"],
            "lps":         kmp["lps"],
        },
        "improvement": {
            "comparisons_saved": max(0, direct["comparisons"] - kmp["comparisons"]),
            "speedup_pct": round(
                (1 - kmp["time_ms"] / direct["time_ms"]) * 100, 1
            ) if direct["time_ms"] > 0 else 0,
        },
    }
