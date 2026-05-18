from pathlib import Path

from game.exporter import exportar_txt_grafica
from game.fusion import fusionar_capas
from game.loaders import cargar_ejemplos
from game.view import graficar_zonas


# EJEMPLOS_BASE = ("ejemplo_python_04", "ejemplo_python_05", "ejemplo_python_06", "ejemplo_python_07")
EJEMPLOS_BASE = ("ejemplo_01", "ejemplo_02", "ejemplo_03")
TITULOS = (
    "Grafica 1 - Layer 1 + Layer 2",
    "Grafica 2 - Layer 3 + Layer 4",
    "Grafica 3 - Layer 5",
)


def carpeta_datos():
    # sample = Path("data/sample")
    sample = Path("data")
    return sample if sample.exists() else Path(".")

def crear_fusiones(ejemplos):
    fusiones = {}
    for nombre, capas in sorted(ejemplos.items()):
        fusiones[nombre] = fusionar_capas(capas, f"fusion_{nombre}")
    return fusiones


def ejecutar():
    ejemplos = cargar_ejemplos(carpeta_datos(), nombres=EJEMPLOS_BASE)
    fusiones = crear_fusiones(ejemplos)
    for numero, (_, fusion) in enumerate(sorted(fusiones.items()), start=1):
        exportar_txt_grafica(fusion, numero)
        titulo = TITULOS[numero - 1] if numero <= len(TITULOS) else fusion.nombre_capa
        graficar_zonas(fusion, titulo=titulo)


if __name__ == "__main__":
    ejecutar()
