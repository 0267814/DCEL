import math
import re

from game.utils import Punto

EPS = 1e-9
ROUND_DIGITS = 8


def clave_punto(p):
    return (round(float(p.x), ROUND_DIGITS), round(float(p.y), ROUND_DIGITS))


def dist2(a, b):
    return (a.x - b.x) ** 2 + (a.y - b.y) ** 2


def cross(a, b, c):
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)


def punto_en_segmento(p, a, b):
    if abs(cross(a, b, p)) > 1e-7:
        return False
    return (min(a.x, b.x) - 1e-7 <= p.x <= max(a.x, b.x) + 1e-7 and
            min(a.y, b.y) - 1e-7 <= p.y <= max(a.y, b.y) + 1e-7)


def parametro(p, a, b):
    dx, dy = b.x - a.x, b.y - a.y
    den = dx * dx + dy * dy
    return ((p.x - a.x) * dx + (p.y - a.y) * dy) / den if den > EPS else 0
def max_and_min_of_x_and_y(a1, a2):
    """Regresa el maximo y minimo de dos puntos en x && y"""
    return ((max(a1.x, a2.x), min(a1.x, a2.x)), (max(a1.y, a2.y), min(a1.y, a2.y)))

def intersecciones(a1, a2, b1, b2):
    max_min_a1_a2 = max_and_min_of_x_and_y(a1, a2) # [0][0] max en x [0][1] min en x
    max_min_b1_b2 = max_and_min_of_x_and_y(b1, b2) # [1][0] max en y [1][1] min en y

    if (max_min_a1_a2[0][1] > max_min_b1_b2[0][0] + EPS or
        max_min_a1_a2[0][0] < max_min_b1_b2[0][1] - EPS or
        max_min_a1_a2[1][1] > max_min_b1_b2[1][0] + EPS or
        max_min_a1_a2[1][0] < max_min_b1_b2[1][1] - EPS):

        return []
    x1, y1, x2, y2 = a1.x, a1.y, a2.x, a2.y
    x3, y3, x4, y4 = b1.x, b1.y, b2.x, b2.y
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    puntos = []
    if abs(den) > EPS:
        px = ((x1 * y2 - y1 * x2) * (x3 - x4) -
              (x1 - x2) * (x3 * y4 - y3 * x4)) / den
        py = ((x1 * y2 - y1 * x2) * (y3 - y4) -
              (y1 - y2) * (x3 * y4 - y3 * x4)) / den
        p = Punto(px, py)
        if punto_en_segmento(p, a1, a2) and punto_en_segmento(p, b1, b2):
            puntos.append(p)
    elif abs(cross(a1, a2, b1)) <= 1e-7:
        puntos = [p for p in (a1, a2, b1, b2)
                  if punto_en_segmento(p, a1, a2) and punto_en_segmento(p, b1, b2)]
    return list({clave_punto(p): p for p in puntos}.values())


def area_poligono(puntos):
    if len(puntos) < 3:
        return 0.0
    return sum(p.x * puntos[(i + 1) % len(puntos)].y -
               puntos[(i + 1) % len(puntos)].x * p.y
               for i, p in enumerate(puntos)) / 2


def punto_en_poligono(p, poligono, incluir_borde=True):
    if len(poligono) < 3:
        return False

    x, y = p.x, p.y

    # Bounding box
    if x < min(q.x for q in poligono) - EPS or x > max(q.x for q in poligono) + EPS:
        return False
    if y < min(q.y for q in poligono) - EPS or y > max(q.y for q in poligono) + EPS:
        return False

    dentro = False
    j = len(poligono) - 1

    for i in range(len(poligono)):
        p1, p2 = poligono[i], poligono[j]

        if punto_en_segmento(p, p1, p2):
            return incluir_borde

        # Ray casting exacto y libre de errores de flotantes
        if (p1.y > y) != (p2.y > y):
            x_interseccion = (p2.x - p1.x) * (y - p1.y) / (p2.y - p1.y) + p1.x
            if x < x_interseccion:
                dentro = not dentro
        j = i

    return dentro


def nombre_seguro(texto):
    return re.sub(r"[^A-Za-z0-9_]+", "_", str(texto)).strip("_") or "obj"


def nombre_pieza(base, indice, total):
    if total <= 1:
        return base
    if total == 2:
        return base + ("p" if indice == 0 else "pp")
    return f"{base}p{indice + 1}"


def agregar_corte(segmento, punto):
    segmento["cortes"][clave_punto(punto)] = punto


def segmentos_base(capas):
    segmentos, usados = [], set()
    for nombre_capa, capa in sorted(capas.items()):
        for arista in capa.aristas.values():
            segmento = _segmento_de_arista(nombre_capa, arista, usados)
            if segmento:
                segmentos.append(segmento)
    return segmentos


def _segmento_de_arista(nombre_capa, arista, usados):
    destino = arista.destino()
    if not arista.origen or not destino:
        return None
    clave = (nombre_capa, tuple(sorted([arista.nombre, arista.pareja.nombre])))
    if arista.pareja is None:
        clave = (nombre_capa, arista.nombre)
    if clave in usados or dist2(arista.origen.punto, destino.punto) < EPS:
        return None
    usados.add(clave)
    pareja = arista.pareja.nombre if arista.pareja else f"{arista.nombre}_rev"
    seg = {"nombre_directo": nombre_seguro(f"{nombre_capa}_{arista.nombre}"),
           "nombre_pareja": nombre_seguro(f"{nombre_capa}_{pareja}"),
           "origen_nombre": arista.origen.nombre, "destino_nombre": destino.nombre,
           "p1": arista.origen.punto, "p2": destino.punto, "cortes": {}}
    agregar_corte(seg, seg["p1"])
    agregar_corte(seg, seg["p2"])
    return seg


def crear_vertices(capa, segmentos):
    puntos, extremos = {}, {}
    for seg in segmentos:
        _registrar_extremo(puntos, extremos, seg["p1"], seg["origen_nombre"])
        _registrar_extremo(puntos, extremos, seg["p2"], seg["destino_nombre"])
        for p in seg["cortes"].values():
            puntos[clave_punto(p)] = p
    usados, mapa, num = set(), {}, 1
    for clave in sorted(puntos):
        nombre = extremos.get(clave, [None])[0]
        if not nombre or nombre in usados:
            nombre, num = f"x{num}", num + 1
        p = puntos[clave]
        capa.agregar_vertice(nombre, p.x, p.y)
        usados.add(nombre)
        mapa[clave] = capa.vertices[nombre]
    return mapa


def _registrar_extremo(puntos, extremos, punto, nombre):
    puntos[clave_punto(punto)] = punto
    extremos.setdefault(clave_punto(punto), []).append(nombre)


def partir_aristas(capa, segmentos, mapa):
    creados = set()  # Historial para purgar superposiciones
    for seg in segmentos:
        cortes = sorted(seg["cortes"].values(), key=lambda p: parametro(p, seg["p1"], seg["p2"]))
        puntos = []
        for p in cortes:
            if not puntos or clave_punto(p) != clave_punto(puntos[-1]):
                puntos.append(p)
        total = len(puntos) - 1
        for i in range(total):
            # Extraemos la clave geométrica única del sub-segmento
            cp1 = clave_punto(puntos[i])
            cp2 = clave_punto(puntos[i + 1])
            clave_sub = tuple(sorted([cp1, cp2]))

            # Fusión real: si otra capa ya generó este borde, lo compartimos (NO lo duplicamos)
            if clave_sub not in creados:
                creados.add(clave_sub)
                _crear_par_aristas(capa, seg, mapa, puntos, i, total)


def _crear_par_aristas(capa, seg, mapa, puntos, i, total):
    n1 = nombre_pieza(seg["nombre_directo"], i, total)
    n2 = nombre_pieza(seg["nombre_pareja"], total - i - 1, total)
    capa.agregar_arista(n1)
    capa.agregar_arista(n2)
    a, b = capa.aristas[n1], capa.aristas[n2]
    a.origen, b.origen = mapa[clave_punto(puntos[i])], mapa[clave_punto(puntos[i + 1])]
    a.pareja, b.pareja = b, a
    a.origen.incidente = a.origen.incidente or a
    b.origen.incidente = b.origen.incidente or b


def reconstruir_sigue_antes(capa):
    salientes = {}
    for arista in capa.aristas.values():
        destino = arista.destino()
        if arista.origen and destino:
            salientes.setdefault(arista.origen.nombre, []).append(arista)
    for lista in salientes.values():
        lista.sort(key=lambda a: math.atan2(a.destino().punto.y - a.origen.punto.y,
                                            a.destino().punto.x - a.origen.punto.x))
    for arista in capa.aristas.values():
        destino = arista.destino()
        if destino and arista.pareja and destino.nombre in salientes:
            lista = salientes[destino.nombre]
            arista.sigue = lista[(lista.index(arista.pareja) - 1) % len(lista)]
            arista.sigue.antes = arista


