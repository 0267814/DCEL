from game.dcel import ListaLigadaAristas
from game.fusion_utils import (
    agregar_corte,
    area_poligono,
    crear_vertices,
    intersecciones,
    partir_aristas,
    punto_en_poligono,
    reconstruir_sigue_antes,
    segmentos_base,
)


def _extraer_ciclos(capa):
    ciclos, visitadas = [], set()
    for inicio in sorted(capa.aristas.values(), key=lambda a: a.nombre):
        if inicio.nombre in visitadas or not inicio.sigue:
            continue
        ciclo, actual, locales = [], inicio, set()
        while actual and actual.nombre not in locales:
            ciclo.append(actual)
            locales.add(actual.nombre)
            actual = actual.sigue
            if actual == inicio:
                break
        visitadas.update(locales)
        if actual == inicio and len(ciclo) >= 3:
            puntos = [a.origen.punto for a in ciclo if a.origen]
            area = area_poligono(puntos)
            if abs(area) > 1e-7:
                ciclos.append({"aristas": ciclo, "puntos": puntos, "area": area})
    return ciclos


def _calcular_caras(capa):
    ciclos = _extraer_ciclos(capa)
    capa.caras = {}
    internos = [c for c in ciclos if c["area"] > 0]
    externos = [c for c in ciclos if c["area"] < 0]
    mapa = {}
    for idx, ciclo in enumerate(sorted(internos, key=lambda c: abs(c["area"])), start=1):
        capa.agregar_cara(f"CARA_{idx}")
        cara = capa.caras[f"CARA_{idx}"]
        cara.externo, cara._tipo = ciclo["aristas"][0], "Interna (Solido)"
        mapa[id(ciclo)] = cara
        for arista in ciclo["aristas"]:
            arista.cara = cara
    exterior = _crear_cara_exterior(capa)
    _asignar_ciclos_externos(externos, internos, mapa, exterior)
    capa._ciclos_calculados = ciclos


def _crear_cara_exterior(capa):
    capa.agregar_cara("CARA_EXTERNA_INF")
    exterior = capa.caras["CARA_EXTERNA_INF"]
    exterior.es_exterior, exterior._tipo = True, "Exterior Infinita"
    return exterior


def _asignar_ciclos_externos(externos, internos, mapa, exterior):
    for ciclo in externos:
        contenedores = [c for c in internos
                        if punto_en_poligono(ciclo["puntos"][0], c["puntos"], False)]
        cara = mapa[id(min(contenedores, key=lambda c: abs(c["area"])))] if contenedores else exterior
        cara.internos.append(ciclo["aristas"][0])
        for arista in ciclo["aristas"]:
            arista.cara = cara


def fusionar_capas(capas, nombre_fusion="fusion"):
    segmentos = segmentos_base(capas)
    for i, s1 in enumerate(segmentos):
        for s2 in segmentos[i + 1:]:
            for punto in intersecciones(s1["p1"], s1["p2"], s2["p1"], s2["p2"]):
                agregar_corte(s1, punto)
                agregar_corte(s2, punto)
    fusion = ListaLigadaAristas(nombre_fusion)
    mapa = crear_vertices(fusion, segmentos)
    partir_aristas(fusion, segmentos, mapa)
    reconstruir_sigue_antes(fusion)
    _calcular_caras(fusion)
    return fusion
