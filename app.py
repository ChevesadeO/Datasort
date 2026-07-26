"""
DataSort - Aplicación Web Principal (Flask)
============================================
Sistema de Clasificación, Búsqueda y Análisis de Eficiencia de Datos
Universidad Tecnológica de Panamá - Centro Regional de Colón

Rutas disponibles:
  GET  /                    → Página principal / Dashboard
  GET  /records             → Listado de registros con paginación
  POST /records/create      → Crear nuevo registro
  POST /records/update      → Actualizar registro existente
  POST /records/delete      → Eliminar registro
  GET  /records/<codigo>    → Detalle de un registro
  POST /load-data           → Cargar datos de prueba automáticamente
  POST /sort                → Ordenar registros
  POST /benchmark           → Ejecutar comparativa de todos los algoritmos
  GET  /export/csv          → Descargar catálogo en CSV
  GET  /api/stats           → Estadísticas del catálogo (JSON)
"""

import sys
import os
import json
import copy
from pathlib import Path
from datetime import datetime

# Agregar el directorio raíz al path para importar el paquete
sys.path.insert(0, str(Path(__file__).parent))

from flask import Flask, render_template, request, jsonify, redirect, url_for, send_file
from algorithms import (
    DataManager, generate_records,
    insertion_sort, bubble_sort, quicksort, heapsort, run_benchmark,
    sequential_search, sequential_search_by_range,
    binary_search, binary_search_numeric,
    direct_string_search, kmp_search,
    run_search_benchmark,
)  # noqa
if False:  # placeholder removed
    DataManager, generate_records,
    insertion_sort, bubble_sort, quicksort, heapsort, run_benchmark


# ─── Inicialización de la aplicación ─────────────────────────────────────────
app = Flask(__name__)
app.secret_key = "datasort-utp-colon-2025"

# Instancia global del gestor de datos
dm = DataManager()

# Mapeo de nombres a funciones de ordenamiento
SORT_ALGORITHMS = {
    "insertion": insertion_sort,
    "bubble":    bubble_sort,
    "quicksort": quicksort,
    "heapsort":  heapsort,
}

# Campos válidos para ordenar
SORT_KEYS = {
    "codigo":    "Código",
    "nombre":    "Nombre",
    "categoria": "Categoría",
    "cantidad":  "Cantidad",
    "precio":    "Precio",
    "fecha":     "Fecha",
}


# ─── Página principal ─────────────────────────────────────────────────────────
@app.route("/")
def index():
    """
    Página principal: muestra el dashboard con estadísticas del catálogo.
    """
    stats = dm.get_stats()
    categories = dm.get_categories()
    # Últimos 5 registros para vista previa
    recent = dm.read_all()[-5:][::-1]
    return render_template(
        "index.html",
        stats=stats,
        categories=categories,
        recent=recent,
        total=dm.count()
    )


# ─── Listado de registros ─────────────────────────────────────────────────────
@app.route("/records")
def records():
    """
    Muestra el catálogo completo con paginación del lado del cliente.
    """
    all_records = dm.read_all()
    categories  = dm.get_categories()
    return render_template(
        "records.html",
        records=all_records,
        categories=categories,
        sort_keys=SORT_KEYS,
        total=len(all_records),
    )


# ─── Crear registro ───────────────────────────────────────────────────────────
@app.route("/records/create", methods=["POST"])
def create_record():
    """Procesa el formulario de creación de un nuevo producto."""
    try:
        record = dm.create(
            nombre      = request.form.get("nombre", "").strip(),
            categoria   = request.form.get("categoria", "").strip(),
            descripcion = request.form.get("descripcion", "").strip(),
            cantidad    = int(request.form.get("cantidad", 0)),
            precio      = float(request.form.get("precio", 0)),
        )
        return jsonify({"success": True, "record": record,
                        "message": f"Producto {record['codigo']} creado exitosamente."})
    except (ValueError, TypeError) as e:
        return jsonify({"success": False, "message": f"Error al crear el registro: {str(e)}"}), 400


# ─── Actualizar registro ──────────────────────────────────────────────────────
@app.route("/records/update", methods=["POST"])
def update_record():
    """Actualiza los campos de un registro existente."""
    try:
        codigo = request.form.get("codigo", "").strip()
        updated = dm.update(
            codigo,
            nombre      = request.form.get("nombre", "").strip(),
            categoria   = request.form.get("categoria", "").strip(),
            descripcion = request.form.get("descripcion", "").strip(),
            cantidad    = int(request.form.get("cantidad", 0)),
            precio      = float(request.form.get("precio", 0)),
        )
        if updated:
            return jsonify({"success": True, "record": updated,
                            "message": f"Producto {codigo} actualizado."})
        return jsonify({"success": False, "message": "Registro no encontrado."}), 404
    except (ValueError, TypeError) as e:
        return jsonify({"success": False, "message": str(e)}), 400


# ─── Eliminar registro ────────────────────────────────────────────────────────
@app.route("/records/delete", methods=["POST"])
def delete_record():
    """Elimina un registro por su código."""
    codigo = request.json.get("codigo", "").strip()
    if dm.delete(codigo):
        return jsonify({"success": True, "message": f"Producto {codigo} eliminado."})
    return jsonify({"success": False, "message": "Registro no encontrado."}), 404


# ─── Detalle de registro ──────────────────────────────────────────────────────
@app.route("/records/<codigo>")
def record_detail(codigo):
    """Muestra el detalle completo de un registro."""
    record = dm.read_by_code(codigo)
    if not record:
        return render_template("404.html"), 404
    return jsonify(record)


# ─── Carga de datos de prueba ─────────────────────────────────────────────────
@app.route("/load-data", methods=["POST"])
def load_data():
    """
    Genera y carga automáticamente datos de prueba en el catálogo.
    Escenarios disponibles: random (caso promedio), sorted (mejor caso),
    reversed (peor caso).
    """
    try:
        count    = int(request.json.get("count",    100))
        scenario = request.json.get("scenario", "random")

        # Validar parámetros
        if count not in (100, 500, 1000, 2500):
            count = 100
        if scenario not in ("random", "sorted", "reversed"):
            scenario = "random"

        loaded = dm.load_test_data(count, scenario)

        scenario_labels = {
            "random":   "aleatorio (caso promedio)",
            "sorted":   "ordenado ASC (mejor caso)",
            "reversed": "ordenado DESC (peor caso)",
        }

        return jsonify({
            "success": True,
            "count":   loaded,
            "message": f"{loaded} registros cargados en escenario {scenario_labels[scenario]}.",
            "scenario": scenario,
        })
    except (ValueError, TypeError) as e:
        return jsonify({"success": False, "message": str(e)}), 400


# ─── Ordenamiento ─────────────────────────────────────────────────────────────
@app.route("/sort", methods=["POST"])
def sort_records():
    """
    Ordena los registros del catálogo usando el algoritmo y criterio indicados.
    Devuelve:
      - Los datos ordenados
      - Métricas de rendimiento (tiempo, comparaciones, intercambios)
      - Snapshot de los primeros 10 datos antes del ordenamiento
    """
    try:
        payload    = request.json
        algorithm  = payload.get("algorithm",  "quicksort")
        key        = payload.get("key",        "codigo")
        ascending  = payload.get("ascending",  True)

        # Validaciones
        if algorithm not in SORT_ALGORITHMS:
            return jsonify({"success": False, "message": "Algoritmo inválido."}), 400
        if key not in SORT_KEYS:
            return jsonify({"success": False, "message": "Criterio de ordenamiento inválido."}), 400

        current_data = dm.read_all()
        if not current_data:
            return jsonify({"success": False, "message": "No hay registros en el catálogo."}), 400

        # Snapshot de los primeros 10 registros ANTES del ordenamiento
        before_snapshot = current_data[:10]

        # Ejecutar el algoritmo seleccionado
        sort_fn = SORT_ALGORITHMS[algorithm]
        result  = sort_fn(current_data, key, ascending)

        # Actualizar los registros en memoria con el resultado ordenado
        dm._records = result["data"]
        dm._save_to_file()

        return jsonify({
            "success":     True,
            "algorithm":   result["algorithm"],
            "key":         key,
            "key_label":   SORT_KEYS[key],
            "ascending":   ascending,
            "n":           result["n"],
            "time_ms":     result["time_ms"],
            "comparisons": result["comparisons"],
            "swaps":       result["swaps"],
            "before":      before_snapshot,
            "after":       result["data"][:10],   # primeros 10 del resultado
            "message":     (
                f"Ordenado por {SORT_KEYS[key]} "
                f"{'ASC' if ascending else 'DESC'} usando {result['algorithm']} "
                f"en {result['time_ms']} ms con {result['comparisons']:,} comparaciones."
            ),
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ─── Benchmark comparativo ────────────────────────────────────────────────────
@app.route("/benchmark", methods=["POST"])
def benchmark():
    """
    Ejecuta los 4 algoritmos de ordenamiento sobre los mismos datos
    para comparar su rendimiento en el escenario actual.

    Devuelve una tabla comparativa con:
      - Tiempo de ejecución (ms)
      - Número de comparaciones
      - Número de intercambios
    """
    try:
        payload   = request.json
        key       = payload.get("key",       "codigo")
        ascending = payload.get("ascending", True)

        current_data = dm.read_all()
        if not current_data:
            return jsonify({"success": False, "message": "No hay registros en el catálogo."}), 400

        if key not in SORT_KEYS:
            return jsonify({"success": False, "message": "Criterio inválido."}), 400

        # Ejecutar benchmark con los 4 algoritmos
        results = run_benchmark(current_data, key, ascending)

        return jsonify({
            "success":   True,
            "n":         len(current_data),
            "key":       SORT_KEYS[key],
            "ascending": ascending,
            "results":   results,
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500



# ─── PÁGINA DE BÚSQUEDA ───────────────────────────────────────────────────────
@app.route("/search")
def search_page():
    """Página principal de búsquedas con todos los algoritmos disponibles."""
    return render_template(
        "search.html",
        total=dm.count(),
        sort_keys=SORT_KEYS,
    )


# ─── BÚSQUEDA SECUENCIAL ──────────────────────────────────────────────────────
@app.route("/search/sequential", methods=["POST"])
def search_sequential():
    """
    Búsqueda secuencial en datos no ordenados.
    Acepta búsqueda por texto (campo + valor) o por rango numérico.
    """
    try:
        payload    = request.json
        mode       = payload.get("mode",  "text")    # 'text' o 'range'
        field      = payload.get("field", "nombre")
        value      = payload.get("value", "")
        exact      = payload.get("exact", False)
        min_val    = float(payload.get("min_val", 0))
        max_val    = float(payload.get("max_val", 999999))

        data = dm.read_all()
        if not data:
            return jsonify({"success": False, "message": "No hay registros."}), 400

        if mode == "range":
            result = sequential_search_by_range(data, field, min_val, max_val)
        else:
            result = sequential_search(data, field, value, exact)

        return jsonify({"success": True, **result})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ─── BÚSQUEDA BINARIA ─────────────────────────────────────────────────────────
@app.route("/search/binary", methods=["POST"])
def search_binary():
    """
    Búsqueda binaria sobre datos ordenados.
    Ordena automáticamente por el campo seleccionado antes de buscar,
    para garantizar que la precondición del algoritmo se cumpla.
    """
    try:
        payload  = request.json
        field    = payload.get("field", "codigo")
        value    = payload.get("value", "")
        numeric  = payload.get("numeric", False)

        data = dm.read_all()
        if not data:
            return jsonify({"success": False, "message": "No hay registros."}), 400

        # Ordenar los datos por el campo antes de aplicar búsqueda binaria
        import copy as _copy
        sorted_data = sorted(
            _copy.deepcopy(data),
            key=lambda r: (
                float(r.get(field, 0))
                if numeric
                else str(r.get(field, "")).lower()
            )
        )

        if numeric:
            result = binary_search_numeric(sorted_data, field, float(value))
        else:
            result = binary_search(sorted_data, field, value)

        return jsonify({
            "success":     True,
            "sorted_by":   field,
            "was_sorted":  True,
            **result,
        })
    except (ValueError, TypeError) as e:
        return jsonify({"success": False, "message": f"Valor inválido: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ─── BÚSQUEDA DIRECTA DE CADENA ───────────────────────────────────────────────
@app.route("/search/string", methods=["POST"])
def search_string_direct():
    """
    Búsqueda directa (naive) de patrón de texto en nombre y descripción.
    Muestra el número de comparaciones realizadas como evidencia del O(n·m).
    """
    try:
        payload = request.json
        pattern = payload.get("pattern", "")
        fields  = payload.get("fields", ["nombre", "descripcion"])

        if not pattern:
            return jsonify({"success": False, "message": "El patrón no puede estar vacío."}), 400

        data = dm.read_all()
        if not data:
            return jsonify({"success": False, "message": "No hay registros."}), 400

        result = direct_string_search(data, pattern, fields)
        return jsonify({"success": True, **result})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ─── BÚSQUEDA KMP ─────────────────────────────────────────────────────────────
@app.route("/search/kmp", methods=["POST"])
def search_kmp():
    """
    Búsqueda avanzada KMP (Knuth-Morris-Pratt).
    Devuelve adicionalmente la tabla LPS del patrón para visualización didáctica.
    """
    try:
        payload = request.json
        pattern = payload.get("pattern", "")
        fields  = payload.get("fields", ["nombre", "descripcion"])

        if not pattern:
            return jsonify({"success": False, "message": "El patrón no puede estar vacío."}), 400

        data = dm.read_all()
        if not data:
            return jsonify({"success": False, "message": "No hay registros."}), 400

        result = kmp_search(data, pattern, fields)
        return jsonify({"success": True, **result})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ─── BENCHMARK DE BÚSQUEDA ────────────────────────────────────────────────────
@app.route("/search/benchmark", methods=["POST"])
def search_benchmark():
    """
    Compara Búsqueda Directa vs KMP sobre el mismo patrón y datos,
    mostrando la diferencia en comparaciones y tiempo de ejecución.
    """
    try:
        payload = request.json
        pattern = payload.get("pattern", "")
        fields  = payload.get("fields", ["nombre", "descripcion"])

        if not pattern:
            return jsonify({"success": False, "message": "El patrón no puede estar vacío."}), 400

        data = dm.read_all()
        if not data:
            return jsonify({"success": False, "message": "No hay registros."}), 400

        result = run_search_benchmark(data, pattern, fields)
        return jsonify({"success": True, **result})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ─── Exportar CSV ─────────────────────────────────────────────────────────────
@app.route("/export/csv")
def export_csv():
    """Descarga el catálogo completo como archivo CSV."""
    export_path = Path(__file__).parent / "data" / "datasort_export.csv"
    dm.export_csv(str(export_path))
    return send_file(
        str(export_path),
        mimetype="text/csv",
        as_attachment=True,
        download_name=f"datasort_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    )


# ─── API de estadísticas ──────────────────────────────────────────────────────
@app.route("/api/stats")
def api_stats():
    """Endpoint JSON con estadísticas del catálogo."""
    return jsonify(dm.get_stats())


@app.route("/api/records")
def api_records():
    """Endpoint JSON con todos los registros (para uso en el frontend)."""
    return jsonify(dm.read_all())


# ─── Punto de entrada ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("  DataSort - Sistema de Clasificación y Análisis de Datos")
    print("  Universidad Tecnológica de Panamá - Centro Regional de Colón")
    print("=" * 60)
    print(f"  Servidor iniciado en: http://127.0.0.1:5000")
    print(f"  Registros actuales : {dm.count()}")
    print("=" * 60)
    app.run(debug=True, host="0.0.0.0", port=5000)
