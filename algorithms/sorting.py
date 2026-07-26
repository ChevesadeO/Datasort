"""
DataSort - Algoritmos de Ordenamiento
======================================
Implementación manual de los algoritmos requeridos:
  - Ordenamiento por Inserción  → O(n²)
  - Ordenamiento Burbuja        → O(n²)
  - Quicksort                   → O(n log n) promedio
  - Heapsort                    → O(n log n)

Cada función devuelve un diccionario con:
  - 'data'         : lista ordenada
  - 'comparisons'  : número de comparaciones realizadas
  - 'swaps'        : número de intercambios o movimientos
  - 'time_ms'      : tiempo de ejecución en milisegundos
"""

import time
import copy


def _get_value(record: dict, key: str):
    """
    Extrae el valor de un campo del registro para comparar.
    Convierte a minúsculas si es string para orden consistente.
    """
    val = record.get(key, "")
    if isinstance(val, str):
        return val.lower()
    return val


# ─────────────────────────────────────────────
#  1. ORDENAMIENTO POR INSERCIÓN
#     Mejor caso  : O(n)   → datos ya ordenados
#     Caso promedio: O(n²)
#     Peor caso   : O(n²)  → datos en orden inverso
# ─────────────────────────────────────────────
def insertion_sort(data: list, key: str, ascending: bool = True) -> dict:
    """
    Ordena una lista de registros usando el algoritmo de Inserción.

    Idea: recorre la lista y, para cada elemento, lo inserta
    en la posición correcta dentro de la parte ya ordenada.

    Args:
        data      : lista de diccionarios (registros)
        key       : campo por el que se ordena
        ascending : True = ascendente, False = descendente

    Returns:
        dict con resultados y métricas de rendimiento
    """
    arr = copy.deepcopy(data)          # trabajar sobre una copia
    comparisons = 0
    swaps = 0
    n = len(arr)

    start = time.perf_counter()

    for i in range(1, n):
        current = arr[i]               # elemento a insertar
        j = i - 1

        # Desplaza elementos mayores (o menores) una posición a la derecha
        while j >= 0:
            comparisons += 1
            val_j    = _get_value(arr[j], key)
            val_curr = _get_value(current, key)

            # Condición de desplazamiento según el orden deseado
            should_shift = (val_j > val_curr) if ascending else (val_j < val_curr)

            if should_shift:
                arr[j + 1] = arr[j]   # desplaza
                swaps += 1
                j -= 1
            else:
                break

        arr[j + 1] = current           # coloca el elemento en su posición

    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "data":        arr,
        "comparisons": comparisons,
        "swaps":       swaps,
        "time_ms":     round(elapsed_ms, 4),
        "algorithm":   "Inserción",
        "key":         key,
        "ascending":   ascending,
        "n":           n,
    }


# ─────────────────────────────────────────────
#  2. ORDENAMIENTO BURBUJA
#     Mejor caso  : O(n)   → con bandera de optimización
#     Caso promedio: O(n²)
#     Peor caso   : O(n²)
# ─────────────────────────────────────────────
def bubble_sort(data: list, key: str, ascending: bool = True) -> dict:
    """
    Ordena una lista de registros usando el algoritmo Burbuja (optimizado).

    Idea: compara pares adyacentes e intercambia si están en el orden
    incorrecto. La bandera 'swapped' detiene el algoritmo temprano
    cuando la lista ya está ordenada (mejor caso O(n)).

    Args:
        data      : lista de diccionarios (registros)
        key       : campo por el que se ordena
        ascending : True = ascendente, False = descendente

    Returns:
        dict con resultados y métricas de rendimiento
    """
    arr = copy.deepcopy(data)
    comparisons = 0
    swaps = 0
    n = len(arr)

    start = time.perf_counter()

    for i in range(n - 1):
        swapped = False                # bandera de optimización

        # Cada pasada lleva el mayor elemento al final
        for j in range(n - 1 - i):
            comparisons += 1
            val_j  = _get_value(arr[j], key)
            val_j1 = _get_value(arr[j + 1], key)

            should_swap = (val_j > val_j1) if ascending else (val_j < val_j1)

            if should_swap:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
                swapped = True

        # Si no hubo intercambios, el arreglo ya está ordenado
        if not swapped:
            break

    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "data":        arr,
        "comparisons": comparisons,
        "swaps":       swaps,
        "time_ms":     round(elapsed_ms, 4),
        "algorithm":   "Burbuja",
        "key":         key,
        "ascending":   ascending,
        "n":           n,
    }


# ─────────────────────────────────────────────
#  3. QUICKSORT
#     Mejor caso  : O(n log n)
#     Caso promedio: O(n log n)
#     Peor caso   : O(n²) → pivote siempre mínimo/máximo
#     Pivote: mediana de tres (mejora el peor caso)
# ─────────────────────────────────────────────
def quicksort(data: list, key: str, ascending: bool = True) -> dict:
    """
    Ordena una lista de registros usando Quicksort con pivote mediana-de-tres.

    Idea: selecciona un pivote, particiona el arreglo en elementos menores
    y mayores al pivote, y aplica recursión a cada partición.
    La estrategia de mediana-de-tres reduce la probabilidad del peor caso.

    Args:
        data      : lista de diccionarios (registros)
        key       : campo por el que se ordena
        ascending : True = ascendente, False = descendente

    Returns:
        dict con resultados y métricas de rendimiento
    """
    arr = copy.deepcopy(data)
    stats = {"comparisons": 0, "swaps": 0}

    start = time.perf_counter()

    def _median_of_three(a, lo, hi):
        """Elige el pivote como mediana entre primer, medio y último elemento."""
        mid = (lo + hi) // 2
        # Ordenar los tres índices (pequeño intercambio, no se cuenta como swap principal)
        if _get_value(a[lo], key) > _get_value(a[mid], key):
            a[lo], a[mid] = a[mid], a[lo]
        if _get_value(a[lo], key) > _get_value(a[hi], key):
            a[lo], a[hi] = a[hi], a[lo]
        if _get_value(a[mid], key) > _get_value(a[hi], key):
            a[mid], a[hi] = a[hi], a[mid]
        # El pivote queda en mid; lo movemos a hi-1 para la partición
        a[mid], a[hi - 1] = a[hi - 1], a[mid]
        return a[hi - 1]

    def _partition(a, lo, hi):
        """Particiona el subarreglo y devuelve el índice final del pivote."""
        if hi - lo < 2:
            # Subarreglo de 1 o 2 elementos
            stats["comparisons"] += 1
            should_swap = (_get_value(a[lo], key) > _get_value(a[hi], key)) if ascending \
                          else (_get_value(a[lo], key) < _get_value(a[hi], key))
            if should_swap:
                a[lo], a[hi] = a[hi], a[lo]
                stats["swaps"] += 1
            return lo

        pivot = _median_of_three(a, lo, hi)
        pivot_val = _get_value(pivot, key)

        i = lo        # puntero izquierdo
        j = hi - 1    # puntero derecho (pivote está en hi-1)

        while True:
            i += 1
            while i < hi:
                stats["comparisons"] += 1
                if ascending:
                    if _get_value(a[i], key) >= pivot_val:
                        break
                else:
                    if _get_value(a[i], key) <= pivot_val:
                        break
                i += 1

            j -= 1
            while j > lo:
                stats["comparisons"] += 1
                if ascending:
                    if _get_value(a[j], key) <= pivot_val:
                        break
                else:
                    if _get_value(a[j], key) >= pivot_val:
                        break
                j -= 1

            if i >= j:
                break
            a[i], a[j] = a[j], a[i]
            stats["swaps"] += 1

        # Restaurar pivote a su posición final
        a[i], a[hi - 1] = a[hi - 1], a[i]
        stats["swaps"] += 1
        return i

    def _quicksort_recursive(a, lo, hi):
        """Función recursiva principal de Quicksort."""
        if lo >= hi:
            return
        p = _partition(a, lo, hi)
        _quicksort_recursive(a, lo, p - 1)
        _quicksort_recursive(a, p + 1, hi)

    n = len(arr)
    if n > 1:
        _quicksort_recursive(arr, 0, n - 1)

    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "data":        arr,
        "comparisons": stats["comparisons"],
        "swaps":       stats["swaps"],
        "time_ms":     round(elapsed_ms, 4),
        "algorithm":   "Quicksort",
        "key":         key,
        "ascending":   ascending,
        "n":           n,
    }


# ─────────────────────────────────────────────
#  4. HEAPSORT
#     Mejor caso  : O(n log n)
#     Caso promedio: O(n log n)
#     Peor caso   : O(n log n)  ← siempre garantizado
# ─────────────────────────────────────────────
def heapsort(data: list, key: str, ascending: bool = True) -> dict:
    """
    Ordena una lista de registros usando Heapsort.

    Idea: construye un montículo máximo (max-heap) o mínimo (min-heap)
    y extrae el elemento raíz repetidamente para obtener el orden deseado.
    Garantiza O(n log n) en todos los casos.

    Args:
        data      : lista de diccionarios (registros)
        key       : campo por el que se ordena
        ascending : True = ascendente (usa max-heap), False = descendente (usa min-heap)

    Returns:
        dict con resultados y métricas de rendimiento
    """
    arr = copy.deepcopy(data)
    comparisons = 0
    swaps = 0
    n = len(arr)

    start = time.perf_counter()

    def _heapify(a, size, root):
        """
        Mantiene la propiedad del heap desde el nodo 'root'.
        Para orden ascendente usamos max-heap (padre ≥ hijos).
        Para orden descendente usamos min-heap (padre ≤ hijos).
        """
        nonlocal comparisons, swaps
        largest = root          # asumimos que la raíz es el mayor/menor
        left  = 2 * root + 1
        right = 2 * root + 2

        # Compara con hijo izquierdo
        if left < size:
            comparisons += 1
            val_left    = _get_value(a[left],   key)
            val_largest = _get_value(a[largest], key)
            if (ascending and val_left > val_largest) or \
               (not ascending and val_left < val_largest):
                largest = left

        # Compara con hijo derecho
        if right < size:
            comparisons += 1
            val_right   = _get_value(a[right],  key)
            val_largest = _get_value(a[largest], key)
            if (ascending and val_right > val_largest) or \
               (not ascending and val_right < val_largest):
                largest = right

        # Si la raíz no es el mayor/menor, intercambia y propaga
        if largest != root:
            a[root], a[largest] = a[largest], a[root]
            swaps += 1
            _heapify(a, size, largest)   # llamada recursiva

    # Fase 1: Construir el heap (de abajo hacia arriba)
    for i in range(n // 2 - 1, -1, -1):
        _heapify(arr, n, i)

    # Fase 2: Extraer elementos del heap uno por uno
    for i in range(n - 1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]    # mueve raíz (max/min) al final
        swaps += 1
        _heapify(arr, i, 0)                 # restaura propiedad del heap

    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "data":        arr,
        "comparisons": comparisons,
        "swaps":       swaps,
        "time_ms":     round(elapsed_ms, 4),
        "algorithm":   "Heapsort",
        "key":         key,
        "ascending":   ascending,
        "n":           n,
    }


# ─────────────────────────────────────────────
#  FUNCIÓN DE BENCHMARK
#  Ejecuta todos los algoritmos sobre el mismo
#  conjunto de datos y retorna tabla comparativa.
# ─────────────────────────────────────────────
def run_benchmark(data: list, key: str, ascending: bool = True) -> list:
    """
    Ejecuta los 4 algoritmos de ordenamiento sobre los mismos datos
    y devuelve una lista con los resultados para comparar.

    Args:
        data      : lista de registros original
        key       : campo de ordenamiento
        ascending : dirección del orden

    Returns:
        Lista de dicts, uno por algoritmo, con métricas
    """
    algorithms = [insertion_sort, bubble_sort, quicksort, heapsort]
    results = []

    for algo in algorithms:
        result = algo(data, key, ascending)
        results.append({
            "algorithm":   result["algorithm"],
            "time_ms":     result["time_ms"],
            "comparisons": result["comparisons"],
            "swaps":       result["swaps"],
            "n":           result["n"],
        })

    return results
