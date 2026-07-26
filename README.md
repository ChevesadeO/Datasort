# DataSort — Sistema de Clasificación, Búsqueda y Análisis de Eficiencia de Datos
**Universidad Tecnológica de Panamá · Centro Regional de Colón**  
Facultad de Ingeniería de Sistemas Computacionales

---

## Descripción
DataSort es una aplicación web desarrollada en **Python + Flask** para gestionar un catálogo de productos tecnológicos, implementar algoritmos de ordenamiento y búsqueda manualmente, y comparar su eficiencia mediante mediciones de tiempo y métricas de rendimiento.

## Fase 1 — Algoritmos de Ordenamiento Implementados

| Algoritmo   | Mejor caso | Caso promedio | Peor caso |
|-------------|-----------|---------------|-----------|
| Inserción   | O(n)      | O(n²)         | O(n²)     |
| Burbuja     | O(n)      | O(n²)         | O(n²)     |
| Quicksort   | O(n log n)| O(n log n)    | O(n²)     |
| Heapsort    | O(n log n)| O(n log n)    | O(n log n)|

## Estructura del proyecto

```
datasort/
├── app.py                    ← Aplicación Flask principal (rutas)
├── requirements.txt          ← Dependencias Python
├── algorithms/
│   ├── __init__.py
│   ├── sorting.py            ← 4 algoritmos de ordenamiento + benchmark
│   └── data_manager.py       ← CRUD + generación de datos + CSV
├── templates/
│   ├── base.html             ← Layout base con sidebar y modales
│   ├── index.html            ← Dashboard con estadísticas
│   └── records.html          ← Catálogo completo con filtros
├── static/                   ← (CSS/JS adicional si se requiere)
└── data/
    └── products.json         ← Persistencia de datos (auto-generado)
```

## Instalación y ejecución

### Requisitos
- Python 3.10 o superior
- pip

### Pasos

```bash
# 1. Clonar o descomprimir el proyecto
cd datasort

# 2. (Opcional) Crear entorno virtual
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
pip install -r requirements.txt

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar la aplicación
python app.py
```

5. Abrir el navegador en: **http://127.0.0.1:5000**

## Funcionalidades

### Gestión de registros (CRUD)
- ✅ Crear productos manualmente con formulario
- ✅ Ver catálogo completo con paginación (25 por página)
- ✅ Editar cualquier campo de un producto
- ✅ Eliminar productos del catálogo

### Generación de datos de prueba
- ✅ 100, 500, 1,000 o 2,500 registros automáticos
- ✅ Tres escenarios: aleatorio, ordenado ASC, ordenado DESC

### Ordenamiento
- ✅ Selección de algoritmo (Inserción, Burbuja, Quicksort, Heapsort)
- ✅ Criterio: código, nombre, categoría, cantidad, precio, fecha
- ✅ Orden ascendente o descendente
- ✅ Métricas en pantalla: tiempo (ms), comparaciones, intercambios
- ✅ Vista antes/después del ordenamiento

### Benchmark comparativo
- ✅ Ejecuta los 4 algoritmos sobre los mismos datos
- ✅ Tabla comparativa de rendimiento
- ✅ Gráfico de barras horizontal con tiempos

### Exportación
- ✅ Descarga del catálogo en formato CSV

## Estructura de cada registro

```json
{
  "codigo":      "PRD-00001",
  "nombre":      "TechPro Ultra Laptop 900",
  "categoria":   "Laptops",
  "descripcion": "Dispositivo de alto rendimiento con tecnología...",
  "cantidad":    150,
  "precio":      1299.99,
  "fecha":       "2024-03-15"
}
```

## API REST (endpoints disponibles)

| Método | Ruta              | Descripción                        |
|--------|-------------------|------------------------------------|
| GET    | `/`               | Dashboard principal                |
| GET    | `/records`        | Catálogo completo                  |
| POST   | `/records/create` | Crear registro                     |
| POST   | `/records/update` | Actualizar registro                |
| POST   | `/records/delete` | Eliminar registro (JSON body)      |
| POST   | `/load-data`      | Generar datos de prueba            |
| POST   | `/sort`           | Ordenar con algoritmo elegido      |
| POST   | `/benchmark`      | Comparativa de los 4 algoritmos    |
| GET    | `/export/csv`     | Descargar CSV                      |
| GET    | `/api/stats`      | Estadísticas JSON                  |
| GET    | `/api/records`    | Todos los registros JSON           |

---

*Proyecto desarrollado para la asignatura Estructura de Datos II — Fase 1, entrega 2 de julio de 2025.*
