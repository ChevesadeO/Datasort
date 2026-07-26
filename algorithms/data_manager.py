"""
DataSort - Gestor de Datos (Catálogo de Productos Tecnológicos)
================================================================
Módulo responsable de:
  - Definir la estructura de los registros
  - Operaciones CRUD (Crear, Leer, Actualizar, Eliminar)
  - Generación automática de datos de prueba
  - Persistencia en archivo JSON
  - Exportación a CSV
"""

import json
import csv
import random
import string
from datetime import datetime, timedelta
from pathlib import Path

# ─── Ruta del archivo de almacenamiento ───────────────────────────────────────
DATA_FILE = Path(__file__).parent.parent / "data" / "products.json"
DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

# ─── Datos para generación aleatoria ─────────────────────────────────────────
_CATEGORIES = [
    "Laptops", "Smartphones", "Tablets", "Monitores",
    "Periféricos", "Almacenamiento", "Redes", "Componentes",
    "Audio", "Cámaras"
]

_BRANDS = [
    "TechPro", "NovaByte", "QuantumX", "CoreEdge", "DataLink",
    "SyncWave", "NexGen", "AlphaComp", "ZeroLag", "ByteForce"
]

_ADJECTIVES = [
    "Ultra", "Pro", "Max", "Elite", "Smart", "Slim", "Rapid",
    "Turbo", "Nano", "Hyper", "Flexi", "Swift", "Boost", "Prime"
]

_PRODUCT_TYPES = {
    "Laptops":        ["Laptop", "Notebook", "Ultrabook", "Workstation"],
    "Smartphones":    ["Smartphone", "Teléfono", "Móvil", "Dispositivo"],
    "Tablets":        ["Tablet", "iPad", "Tableta", "E-Reader"],
    "Monitores":      ["Monitor", "Pantalla", "Display", "Panel 4K"],
    "Periféricos":    ["Teclado", "Mouse", "Webcam", "Auriculares", "Hub USB"],
    "Almacenamiento": ["SSD", "HDD", "NVMe", "Memoria USB", "Tarjeta SD"],
    "Redes":          ["Router", "Switch", "Antena WiFi", "Adaptador LAN"],
    "Componentes":    ["Procesador", "RAM", "GPU", "Placa Base", "Fuente"],
    "Audio":          ["Bocina", "Audífonos", "Micrófono", "Amplificador"],
    "Cámaras":        ["Cámara IP", "Webcam HD", "Cámara 360", "Dashcam"],
}

_DESCRIPTIONS_TEMPLATE = [
    "Dispositivo de alto rendimiento con tecnología de última generación.",
    "Diseñado para profesionales que exigen velocidad y confiabilidad.",
    "Conectividad avanzada con soporte para múltiples plataformas.",
    "Ideal para trabajo remoto y entornos empresariales exigentes.",
    "Certificado bajo estándares internacionales de calidad ISO.",
    "Integra inteligencia artificial para optimizar el desempeño.",
    "Batería de larga duración con carga rápida incluida.",
    "Garantía extendida de 3 años con soporte técnico 24/7.",
    "Compatible con los principales sistemas operativos del mercado.",
    "Construcción robusta con materiales de aleación de aluminio.",
]


def _generate_code(index: int) -> str:
    """Genera un código único con formato PRD-XXXXX."""
    return f"PRD-{index:05d}"


def _random_date(start_year: int = 2022, end_year: int = 2025) -> str:
    """Genera una fecha aleatoria en formato YYYY-MM-DD."""
    start = datetime(start_year, 1, 1)
    end   = datetime(end_year, 12, 31)
    delta = end - start
    random_days = random.randint(0, delta.days)
    return (start + timedelta(days=random_days)).strftime("%Y-%m-%d")


def generate_records(count: int, scenario: str = "random") -> list:
    """
    Genera 'count' registros de productos tecnológicos de forma automática.

    Args:
        count    : número de registros a generar
        scenario : 'random'   → datos aleatorios (caso promedio)
                   'sorted'   → datos ordenados ASC por código (mejor caso)
                   'reversed' → datos ordenados DESC por código (peor caso)

    Returns:
        Lista de diccionarios con la estructura del registro
    """
    records = []

    for i in range(1, count + 1):
        category = random.choice(_CATEGORIES)
        brand    = random.choice(_BRANDS)
        adj      = random.choice(_ADJECTIVES)
        ptype    = random.choice(_PRODUCT_TYPES[category])
        name     = f"{brand} {adj} {ptype} {random.randint(1, 9)}00"
        desc     = random.choice(_DESCRIPTIONS_TEMPLATE)

        record = {
            "codigo":      _generate_code(i),
            "nombre":      name,
            "categoria":   category,
            "descripcion": desc,
            "cantidad":    random.randint(1, 500),
            "precio":      round(random.uniform(9.99, 2999.99), 2),
            "fecha":       _random_date(),
        }
        records.append(record)

    # Ajustar el escenario de prueba
    if scenario == "sorted":
        # Mejor caso: ya ordenados ascendentemente por código
        records.sort(key=lambda r: r["codigo"])
    elif scenario == "reversed":
        # Peor caso: ordenados en forma inversa por código
        records.sort(key=lambda r: r["codigo"], reverse=True)
    # scenario == "random" → no se modifica (ya es aleatorio)

    return records


# ─────────────────────────────────────────────────────────────────────────────
#  CLASE PRINCIPAL: DataManager
# ─────────────────────────────────────────────────────────────────────────────
class DataManager:
    """
    Gestiona el catálogo de productos: CRUD + persistencia + exportación.
    Almacena los registros en memoria como lista de diccionarios y los
    persiste en un archivo JSON para mantener datos entre sesiones.
    """

    def __init__(self):
        """Inicializa el gestor y carga los datos existentes del archivo."""
        self._records: list = []
        self._next_id: int  = 1
        self._load_from_file()

    # ── Persistencia ─────────────────────────────────────────────────────────

    def _load_from_file(self) -> None:
        """Carga los registros desde el archivo JSON si existe."""
        if DATA_FILE.exists():
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    payload = json.load(f)
                    self._records  = payload.get("records", [])
                    self._next_id  = payload.get("next_id", 1)
            except (json.JSONDecodeError, KeyError):
                # Archivo corrupto → inicializar vacío
                self._records = []
                self._next_id = 1

    def _save_to_file(self) -> None:
        """Persiste los registros actuales en el archivo JSON."""
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(
                {"records": self._records, "next_id": self._next_id},
                f, ensure_ascii=False, indent=2
            )

    # ── CRUD ─────────────────────────────────────────────────────────────────

    def create(self, nombre: str, categoria: str, descripcion: str,
               cantidad: int, precio: float) -> dict:
        """
        Crea un nuevo registro y lo agrega al catálogo.

        Args:
            nombre      : nombre del producto
            categoria   : categoría del producto
            descripcion : descripción detallada
            cantidad    : stock disponible
            precio      : precio unitario en USD

        Returns:
            El registro creado con su código asignado
        """
        record = {
            "codigo":      _generate_code(self._next_id),
            "nombre":      nombre.strip(),
            "categoria":   categoria.strip(),
            "descripcion": descripcion.strip(),
            "cantidad":    int(cantidad),
            "precio":      round(float(precio), 2),
            "fecha":       datetime.now().strftime("%Y-%m-%d"),
        }
        self._records.append(record)
        self._next_id += 1
        self._save_to_file()
        return record

    def read_all(self) -> list:
        """Retorna todos los registros del catálogo."""
        return self._records

    def read_by_code(self, codigo: str) -> dict | None:
        """
        Busca un registro por su código único.

        Args:
            codigo : código a buscar (ej. 'PRD-00001')

        Returns:
            El registro encontrado o None si no existe
        """
        for record in self._records:
            if record["codigo"].upper() == codigo.upper():
                return record
        return None

    def update(self, codigo: str, **fields) -> dict | None:
        """
        Actualiza los campos de un registro existente.

        Args:
            codigo  : código del registro a actualizar
            **fields: campos y valores a modificar

        Returns:
            El registro actualizado o None si no se encontró
        """
        for record in self._records:
            if record["codigo"].upper() == codigo.upper():
                allowed = {"nombre", "categoria", "descripcion", "cantidad", "precio"}
                for field, value in fields.items():
                    if field in allowed:
                        if field in ("cantidad",):
                            record[field] = int(value)
                        elif field in ("precio",):
                            record[field] = round(float(value), 2)
                        else:
                            record[field] = str(value).strip()
                self._save_to_file()
                return record
        return None

    def delete(self, codigo: str) -> bool:
        """
        Elimina un registro por su código.

        Args:
            codigo : código del registro a eliminar

        Returns:
            True si fue eliminado, False si no existía
        """
        original_len = len(self._records)
        self._records = [r for r in self._records if r["codigo"].upper() != codigo.upper()]
        if len(self._records) < original_len:
            self._save_to_file()
            return True
        return False

    def count(self) -> int:
        """Retorna el número total de registros en el catálogo."""
        return len(self._records)

    # ── Carga masiva ─────────────────────────────────────────────────────────

    def load_test_data(self, count: int, scenario: str = "random") -> int:
        """
        Carga datos de prueba generados automáticamente.
        Reemplaza los registros actuales con los nuevos datos.

        Args:
            count    : número de registros a generar (100, 500, 1000, 2500)
            scenario : 'random', 'sorted' o 'reversed'

        Returns:
            Cantidad de registros cargados
        """
        self._records = generate_records(count, scenario)
        self._next_id = count + 1
        self._save_to_file()
        return len(self._records)

    # ── Exportación ───────────────────────────────────────────────────────────

    def export_csv(self, filepath: str, data: list = None) -> str:
        """
        Exporta los registros (o un subconjunto) a un archivo CSV.

        Args:
            filepath : ruta del archivo de salida
            data     : lista de registros a exportar (None = todos)

        Returns:
            Ruta del archivo generado
        """
        records = data if data is not None else self._records
        if not records:
            return filepath

        fieldnames = ["codigo", "nombre", "categoria", "descripcion",
                      "cantidad", "precio", "fecha"]

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)

        return filepath

    def get_categories(self) -> list:
        """Retorna la lista de categorías únicas presentes en el catálogo."""
        return sorted(list({r["categoria"] for r in self._records}))

    def get_stats(self) -> dict:
        """Retorna estadísticas básicas del catálogo."""
        if not self._records:
            return {"total": 0, "categories": 0, "avg_price": 0,
                    "total_stock": 0, "max_price": 0, "min_price": 0}

        prices    = [r["precio"]   for r in self._records]
        quantities = [r["cantidad"] for r in self._records]

        return {
            "total":       len(self._records),
            "categories":  len(self.get_categories()),
            "avg_price":   round(sum(prices) / len(prices), 2),
            "total_stock": sum(quantities),
            "max_price":   max(prices),
            "min_price":   min(prices),
        }
