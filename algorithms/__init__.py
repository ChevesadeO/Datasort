"""
DataSort - Paquete de Algoritmos
==================================
Expone los módulos de ordenamiento, búsqueda y gestión de datos.
"""
from .sorting import insertion_sort, bubble_sort, quicksort, heapsort, run_benchmark
from .data_manager import DataManager, generate_records
from .searching import (
    sequential_search, sequential_search_by_range,
    binary_search, binary_search_numeric,
    direct_string_search, kmp_search,
    run_search_benchmark,
)

__all__ = [
    # Ordenamiento
    "insertion_sort", "bubble_sort", "quicksort", "heapsort", "run_benchmark",
    # Gestión de datos
    "DataManager", "generate_records",
    # Búsqueda
    "sequential_search", "sequential_search_by_range",
    "binary_search", "binary_search_numeric",
    "direct_string_search", "kmp_search",
    "run_search_benchmark",
]
