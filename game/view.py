import math

from game.fusion import area_poligono, punto_en_poligono
from game.utils import Punto


def _pygame():
    try:
        import pygame
        return pygame
    except ModuleNotFoundError:
        print("pygame no esta instalado; se omitio la ventana grafica.")
        return None


def _transformador(capa, ancho, alto):
    puntos = [(v.punto.x, v.punto.y) for v in capa.vertices.values()]
    if not puntos:
        return lambda x, y: (ancho // 2, alto // 2), lambda px, py: Punto(0, 0)
    xs, ys = [p[0] for p in puntos], [p[1] for p in puntos]
    dx, dy = (max(xs) - min(xs)) or 1, (max(ys) - min(ys)) or 1
    escala = min((ancho - 140) / dx, (alto - 140) / dy)
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    pantalla = lambda x, y: (int(ancho / 2 + (x - cx) * escala),
                             int(alto / 2 - (y - cy) * escala))
    mundo = lambda px, py: Punto((px - ancho / 2) / escala + cx,
                                 (alto / 2 - py) / escala + cy)
    return pantalla, mundo


def _caras_render(capa):
    # Ampliamos la paleta para que no se repitan los colores fácilmente y no te confundas
    colores = [
        (174, 214, 241), (169, 223, 191), (249, 231, 159),
        (245, 203, 167), (210, 180, 222), (163, 228, 215),
        (255, 182, 193), (255, 228, 181), (152, 251, 152),
        (176, 224, 230), (221, 160, 221), (240, 230, 140)
    ]
    items = []
    caras = [c for c in capa.caras.values() if not c.es_exterior and c.externo]
    for i, cara in enumerate(caras):
        pts = [a.origen.punto for a in capa.ciclo_desde_arista(cara.externo) if a.origen]
        huecos = [[a.origen.punto for a in capa.ciclo_desde_arista(h) if a.origen]
                  for h in cara.internos]
        items.append({"nombre": cara.nombre, "puntos": pts, "huecos": huecos,
                      "area": abs(area_poligono(pts)), "color": colores[i % len(colores)]})
    return sorted(items, key=lambda x: x["area"], reverse=True)


def _poligono_alpha(pg, sup, puntos, color, alpha):
    if len(puntos) < 3:
        return
    xs, ys = [p[0] for p in puntos], [p[1] for p in puntos]
    mini = min(xs), min(ys)
    temp = pg.Surface((max(xs) - mini[0] + 1, max(ys) - mini[1] + 1), pg.SRCALPHA)
    relativos = [(x - mini[0], y - mini[1]) for x, y in puntos]
    pg.draw.polygon(temp, (*color, int(alpha * 255)), relativos)
    sup.blit(temp, mini)


def _cara_en_click(caras, punto):
    for item in reversed(caras):
        if not punto_en_poligono(punto, item["puntos"], False):
            continue
        if any(punto_en_poligono(punto, h, True) for h in item["huecos"]):
            continue
        return item["nombre"]
    return None


def graficar_zonas(capa, titulo=None):
    pg = _pygame()
    if pg is None:
        return
    pg.init()
    ancho, alto = 800, 800
    pantalla = pg.display.set_mode((ancho, alto))
    pg.display.set_caption(titulo or capa.nombre_capa)
    fuente = pg.font.SysFont("Arial", 20, bold=True)
    a_pantalla, a_mundo = _transformador(capa, ancho, alto)
    caras, pintadas, rojo = _caras_render(capa), {}, (231, 76, 60)
    while True:
        for ev in pg.event.get():
            if ev.type == pg.QUIT or (ev.type == pg.KEYDOWN and ev.key == pg.K_ESCAPE):
                pg.quit()
                return
            if ev.type == pg.MOUSEBUTTONDOWN and ev.button == 1:
                punto = a_mundo(*ev.pos)
                nombre = _cara_en_click(caras, punto) or "CARA_EXTERNA_INF"
                pintadas[nombre] = None if pintadas.get(nombre) == rojo else rojo
        _dibujar(pg, pantalla, capa, caras, pintadas, a_pantalla, titulo or capa.nombre_capa, fuente)


def _dibujar(pg, pantalla, capa, caras, pintadas, a_pantalla, titulo, fuente):
    fondo = pintadas.get("CARA_EXTERNA_INF") or (255, 255, 255)
    pantalla.fill(fondo)
    for item in caras:
        _dibujar_cara(pg, pantalla, item, pintadas, fondo, a_pantalla)
    for arista in capa.aristas.values():
        destino = arista.destino()
        if arista.origen and destino:
            _flecha(pg, pantalla, a_pantalla(arista.origen.punto.x, arista.origen.punto.y),
                    a_pantalla(destino.punto.x, destino.punto.y))
    for v in capa.vertices.values():
        pg.draw.circle(pantalla, (0, 0, 0), a_pantalla(v.punto.x, v.punto.y), 5)
    pantalla.blit(fuente.render(titulo, True, (30, 30, 30)), (20, 20))
    pg.display.flip()


def _dibujar_cara(pg, pantalla, item, pintadas, fondo, a_pantalla):
    puntos = [a_pantalla(p.x, p.y) for p in item["puntos"]]
    color = pintadas.get(item["nombre"])

    color_a_pintar = color if color else item["color"]
    pg.draw.polygon(pantalla, color_a_pintar, puntos)

    pg.draw.polygon(pantalla, (0, 0, 0), puntos, 2)

    # Dibuja los huecos interiores
    for hueco in item["huecos"]:
        hp = [a_pantalla(p.x, p.y) for p in hueco]
        # CAMBIO: Los huecos se pintan siempre de blanco, ya no dependen de la variable 'fondo'
        pg.draw.polygon(pantalla, (255, 255, 255), hp)
        pg.draw.polygon(pantalla, (255, 0, 0), hp, 2)


def _flecha(pg, superficie, inicio, fin):
    pg.draw.line(superficie, (70, 130, 180), inicio, fin, 2)
    ang = math.atan2(fin[1] - inicio[1], fin[0] - inicio[0])
    p1 = (fin[0] - 10 * math.cos(ang - math.pi / 6), fin[1] - 10 * math.sin(ang - math.pi / 6))
    p2 = (fin[0] - 10 * math.cos(ang + math.pi / 6), fin[1] - 10 * math.sin(ang + math.pi / 6))
    pg.draw.polygon(superficie, (70, 130, 180), [fin, p1, p2])
