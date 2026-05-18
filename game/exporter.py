def _nombre(obj):
    return obj.nombre if obj else "None"


def exportar_txt_grafica(capa, numero):
    exportar_vertices(capa, f"verticesGrafica{numero}.txt")
    exportar_aristas(capa, f"aristasGrafica{numero}.txt")
    exportar_caras(capa, f"carasGrafica{numero}.txt")


def exportar_vertices(capa, ruta):
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(f"Total de vertices: {len(capa.vertices)}\n")
        f.write("Nombre\tx\ty\tIncidente\n")
        for v in capa.vertices.values():
            f.write(f"{v.nombre}\t{v.punto.x:g}\t{v.punto.y:g}\t{_nombre(v.incidente)}\n")


def exportar_aristas(capa, ruta):
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(f"Total de aristas: {len(capa.aristas)}\n")
        f.write("Nombre\tOrigen\tDestino\tPareja\tCara\tSigue\tAntes\n")
        for a in capa.aristas.values():
            f.write(f"{a.nombre}\t{_nombre(a.origen)}\t{_nombre(a.destino())}\t")
            f.write(f"{_nombre(a.pareja)}\t{_nombre(a.cara)}\t")
            f.write(f"{_nombre(a.sigue)}\t{_nombre(a.antes)}\n")


def exportar_caras(capa, ruta):
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(f"Total de caras: {len(capa.caras)}\n")
        f.write("Nombre\tTipo\tExterno\tInternos\n")
        for c in capa.caras.values():
            internos = ",".join(a.nombre for a in c.internos) or "None"
            f.write(f"{c.nombre}\t{c._tipo}\t{_nombre(c.externo)}\t{internos}\n")
