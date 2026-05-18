from game.utils import AristaLLA, CaraLLA, Punto, VerticeLLA


class ListaLigadaAristas:
    def __init__(self, nombre_capa=""):
        self.nombre_capa = nombre_capa
        self.vertices = {}
        self.aristas = {}
        self.caras = {}
        self.caras_activas = []

    def agregar_vertice(self, nombre, x, y):
        self.vertices[nombre] = VerticeLLA(nombre, Punto(float(x), float(y)))

    def agregar_arista(self, nombre):
        if nombre not in self.aristas:
            self.aristas[nombre] = AristaLLA(nombre)

    def agregar_cara(self, nombre):
        if nombre not in self.caras:
            self.caras[nombre] = CaraLLA(nombre)

    def ciclo_desde_arista(self, inicio):
        ciclo, actual, visitadas = [], inicio, set()
        while actual is not None and actual.nombre not in visitadas:
            ciclo.append(actual)
            visitadas.add(actual.nombre)
            actual = actual.sigue
            if actual == inicio:
                break
        return ciclo

    def puntos_ciclo(self, inicio):
        return [(a.origen.punto.x, a.origen.punto.y)
                for a in self.ciclo_desde_arista(inicio) if a.origen]
