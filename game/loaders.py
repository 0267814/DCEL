import os
import re

from game.dcel import ListaLigadaAristas

VERTICES, ARISTAS, CARAS, ACTIVOS = ".vertices", ".aristas", ".caras", ".activos"


def _leer(ruta):
    try:
        with open(ruta, encoding="utf-8") as f:
            return f.read()
    except UnicodeDecodeError:
        with open(ruta, encoding="latin-1") as f:
            return f.read()


def _lineas_utiles(texto):
    basura = ("archivo", "caras activas", "nombre")
    return [linea.strip() for linea in texto.splitlines()
            if linea.strip()
            and not linea.lower().startswith(basura)
            and not set(linea.strip()) <= {"#", " "}]


def _parsear_lista(texto):
    texto = texto.strip()
    if not texto or texto.lower() == "none":
        return []
    if texto.startswith("[") and texto.endswith("]"):
        return [x.strip() for x in texto[1:-1].split(",") if x.strip()]
    return [texto]


def _cargar_vertices(capa, texto):
    for linea in _lineas_utiles(texto):
        partes = linea.split()
        if len(partes) >= 4:
            capa.agregar_vertice(partes[0], partes[1], partes[2])
            capa.vertices[partes[0]]._inc_tmp = partes[3]


def _cargar_aristas(capa, texto):
    for linea in _lineas_utiles(texto):
        partes = linea.split()
        if len(partes) < 6:
            continue
        nombre, origen, pareja, cara, sigue, antes = partes[:6]
        capa.agregar_arista(nombre)
        capa.agregar_cara(cara)
        arista = capa.aristas[nombre]
        arista._origen_tmp = origen
        arista._pareja_tmp = pareja
        arista._cara_tmp = cara
        arista._sigue_tmp = sigue
        arista._antes_tmp = antes


def _cargar_caras(capa, texto):
    patron = r"^(\S+)\s+(\[[^\]]*\]|None|\S+)\s+(\S+)"
    for linea in _lineas_utiles(texto):
        match = re.match(patron, linea)
        if not match:
            continue
        capa.agregar_cara(match.group(1))
        cara = capa.caras[match.group(1)]
        cara._internos_tmp = _parsear_lista(match.group(2))
        externos = _parsear_lista(match.group(3))
        cara._externo_tmp = externos[0] if externos else None


def _cargar_activos(capa, texto):
    capa.caras_activas = list(_lineas_utiles(texto))


def _resolver(capa):
    for v in capa.vertices.values():
        v.incidente = capa.aristas.get(getattr(v, "_inc_tmp", None))
    for a in capa.aristas.values():
        a.origen = capa.vertices.get(getattr(a, "_origen_tmp", None))
        a.pareja = capa.aristas.get(getattr(a, "_pareja_tmp", None))
        a.cara = capa.caras.get(getattr(a, "_cara_tmp", None))
        a.sigue = capa.aristas.get(getattr(a, "_sigue_tmp", None))
        a.antes = capa.aristas.get(getattr(a, "_antes_tmp", None))
    for c in capa.caras.values():
        c.internos = [capa.aristas[n] for n in getattr(c, "_internos_tmp", []) if n in capa.aristas]
        c.externo = capa.aristas.get(getattr(c, "_externo_tmp", None))


def _archivos_por_layer(ruta_carpeta):
    grupos = {}
    for archivo in sorted(os.listdir(ruta_carpeta)):
        ruta = os.path.join(ruta_carpeta, archivo)
        if not os.path.isfile(ruta):
            continue
        nombre = archivo.lower()
        for ext in (VERTICES, ARISTAS, CARAS, ACTIVOS):
            if nombre.endswith(ext):
                grupos.setdefault(archivo[:-len(ext)], {})[ext] = _leer(ruta)
                break
        else:
            if "activo" in nombre:
                prefijo = re.split(r"[_\.]activo", archivo, flags=re.IGNORECASE)[0]
                grupos.setdefault(prefijo, {})[ACTIVOS] = _leer(ruta)
    return grupos


def cargar_carpeta(ruta_carpeta):
    cargadores = {
        VERTICES: _cargar_vertices,
        ARISTAS: _cargar_aristas,
        CARAS: _cargar_caras,
        ACTIVOS: _cargar_activos,
    }
    capas = {}
    for prefijo, archivos in sorted(_archivos_por_layer(ruta_carpeta).items()):
        capa = ListaLigadaAristas(prefijo)
        for ext, cargador in cargadores.items():
            if ext in archivos:
                cargador(capa, archivos[ext])
        _resolver(capa)
        capas[prefijo] = capa
    return capas


def cargar_ejemplos(carpeta_base=".", nombres=None):
    carpeta_base = os.fspath(carpeta_base)
    permitidos = set(nombres or [])
    ejemplos = {}
    for entrada in sorted(os.listdir(carpeta_base)):
        if permitidos and entrada not in permitidos:
            continue
        ruta = os.path.join(carpeta_base, entrada)
        if os.path.isdir(ruta) and entrada.lower().startswith("ejemplo"):
            capas = cargar_carpeta(ruta)
            if capas:
                ejemplos[entrada] = capas
    return ejemplos
