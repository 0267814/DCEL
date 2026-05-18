from dataclasses import dataclass
import math

# ============================================================
# BLOQUE 1 — CLASES BASE
# ============================================================

@dataclass
class Punto:
    x: float
    y: float

    def trasladar(self, dx, dy):
        return Punto(self.x + dx, self.y + dy)

    def rotar(self, angulo):
        x_p = self.x * math.cos(angulo) - self.y * math.sin(angulo)
        y_p = self.x * math.sin(angulo) + self.y * math.cos(angulo)
        return Punto(x_p, y_p)

    def a_polares(self):
        r = math.sqrt(self.x**2 + self.y**2)
        theta = math.atan2(self.y, self.x)
        return r, theta

    def distancia(self, other):
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)

    def __eq__(self, other):
        epsilon = 0.001
        return self.distancia(other) < epsilon


class Linea:
    def __init__(self, p1, p2):
        self.A = p1.y - p2.y
        self.B = p2.x - p1.x
        self.C = p1.x * p2.y - p2.x * p1.y

    def __str__(self):
        return f"{self.A}x + {self.B}y + {self.C} = 0"

    def distancia(self, p):
        return abs(self.A * p.x + self.B * p.y + self.C) / math.sqrt(self.A**2 + self.B**2)

    def interseccion(self, other):
        det = self.A * other.B - other.A * self.B
        if abs(det) < 1e-6:
            return None
        x = (self.B * other.C - other.B * self.C) / det
        y = (other.A * self.C - self.A * other.C) / det
        return Punto(x, y)


class Segmento:
    def __init__(self, p1, p2):
        self.p1 = p1
        self.p2 = p2

    def longitud(self):
        return self.p1.distancia(self.p2)

    def angulo(self):
        return math.atan2(self.p2.y - self.p1.y, self.p2.x - self.p1.x)

    def linea(self):
        return Linea(self.p1, self.p2)

    def distancia(self, p):
        dx = self.p2.x - self.p1.x
        dy = self.p2.y - self.p1.y
        t = ((p.x - self.p1.x) * dx + (p.y - self.p1.y) * dy) / (dx * dx + dy * dy)
        if t < 0:
            return p.distancia(self.p1)
        elif t > 1:
            return p.distancia(self.p2)
        else:
            return self.linea().distancia(p)


# ============================================================
# BLOQUE 2 — ESTRUCTURAS DCEL
# ============================================================

class VerticeLLA:
    def __init__(self, nombre, punto):
        self.nombre    = nombre
        self.punto     = punto
        self.incidente = None

    def __repr__(self):
        inc = self.incidente.nombre if self.incidente else None
        return f"VerticeLLA({self.nombre}, ({self.punto.x}, {self.punto.y}), incidente={inc})"


class AristaLLA:
    def __init__(self, nombre):
        self.nombre = nombre
        self.origen = None
        self.pareja = None
        self.cara   = None
        self.sigue  = None
        self.antes  = None

    def destino(self):
        if self.pareja is not None:
            return self.pareja.origen
        return None

    def segmento(self):
        if self.origen is not None and self.destino() is not None:
            return Segmento(self.origen.punto, self.destino().punto)
        return None

    def __repr__(self):
        return f"AristaLLA({self.nombre})"


class CaraLLA:
    def __init__(self, nombre):
        self.nombre   = nombre
        self.internos = []  # Ciclos internos (Huecos)
        self.externo  = None # Ciclo externo (Frontera del sólido)
        self.es_exterior = False
        self._tipo    = "desconocido"

    def __repr__(self):
        internos_nombres = [a.nombre for a in self.internos]
        externo_nombre   = self.externo.nombre if self.externo else None
        return f"CaraLLA({self.nombre}, internos={internos_nombres}, externo={externo_nombre}, tipo={self._tipo})"
