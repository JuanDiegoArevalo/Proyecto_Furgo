"""Recorridos de cables y tuberías por corredores, y cálculos de secciones, fusibles y consumos."""
from __future__ import annotations

import heapq
from math import dist

from .modelo import Pieza

RHO_CU = 0.0175  # Ω·mm²/m, cobre a 20 °C
SECCIONES = [1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120]
# Intensidad admisible orientativa (A) para cable flexible unipolar al aire, tramos cortos
ADMISIBLE = {1.5: 15, 2.5: 20, 4: 30, 6: 40, 10: 60, 16: 80, 25: 110, 35: 135, 50: 170, 70: 215, 95: 260, 120: 300}
FUSIBLES = [1, 2, 3, 5, 7.5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 100, 125, 150, 200, 250, 300, 350, 400]
SECCION_MINIMA = {"dc12": 1.5, "ac230": 1.5, "principal": 6, "solar": 4}

COLORES_ELEC = {"principal": "#c0392b", "dc12": "#e3a21a", "ac230": "#8e44ad", "solar": "#16a085"}
NOMBRES_ELEC = {"principal": "Principal 12 V", "dc12": "Circuito 12 V", "ac230": "230 V", "solar": "Solar"}
COLORES_AGUA = {"fria": "#2f86d6", "caliente": "#d6453d", "gris": "#8d6e63", "llenado": "#17a2b8", "venteo": "#95a5a6"}
NOMBRES_AGUA = {"fria": "Agua fría", "caliente": "Agua caliente (prevista)", "gris": "Aguas grises",
                "llenado": "Llenado y vaciado", "venteo": "Venteo"}


class Red:
    """Grafo de corredores sobre el que se buscan los recorridos más cortos."""

    def __init__(self, corredores):
        self.nodos: list[tuple] = []
        self.ady: dict[int, list[tuple[int, float]]] = {}
        self.segmentos: list[tuple[int, int]] = []
        for c in corredores:
            ids = [self._nodo(tuple(p)) for p in c["puntos"]]
            for a, b in zip(ids, ids[1:]):
                self._arista(a, b)

    def _nodo(self, p):
        p = tuple(float(v) for v in p)
        for i, q in enumerate(self.nodos):
            if dist(p, q) < 1:
                return i
        self.nodos.append(p)
        self.ady[len(self.nodos) - 1] = []
        return len(self.nodos) - 1

    def _arista(self, a, b):
        d = dist(self.nodos[a], self.nodos[b])
        self.ady[a].append((b, d))
        self.ady[b].append((a, d))
        self.segmentos.append((a, b))

    def enganchar(self, p):
        """Proyecta p sobre el corredor más cercano y añade ese punto al grafo."""
        mejor = None
        for a, b in self.segmentos:
            pa, pb = self.nodos[a], self.nodos[b]
            ab = [pb[i] - pa[i] for i in range(3)]
            l2 = sum(v * v for v in ab) or 1
            t = max(0.0, min(1.0, sum((p[i] - pa[i]) * ab[i] for i in range(3)) / l2))
            q = tuple(pa[i] + t * ab[i] for i in range(3))
            d = dist(p, q)
            if mejor is None or d < mejor[0]:
                mejor = (d, q, a, b)
        _, q, a, b = mejor
        n = self._nodo(q)
        if n not in (a, b):
            self._arista(n, a)
            self._arista(n, b)
        return n, q

    def camino(self, i, j):
        dists, prev, cola = {i: 0.0}, {}, [(0.0, i)]
        while cola:
            d, u = heapq.heappop(cola)
            if u == j:
                break
            if d > dists.get(u, float("inf")):
                continue
            for v, w in self.ady[u]:
                if d + w < dists.get(v, float("inf")):
                    dists[v], prev[v] = d + w, u
                    heapq.heappush(cola, (d + w, v))
        out = [j]
        while out[-1] != i:
            out.append(prev[out[-1]])
        return [self.nodos[k] for k in reversed(out)]


def _bajante(p, q):
    """Tramo ortogonal desde un punto hasta su enganche: primero en vertical y luego en horizontal."""
    return [tuple(p), (p[0], p[1], q[2]), tuple(q)]


def _limpiar(pts):
    out = []
    for p in pts:
        p = tuple(round(v, 1) for v in p)
        if not out or dist(out[-1], p) > 1:
            out.append(p)
    return out


def longitud(pts) -> float:
    return sum(dist(a, b) for a, b in zip(pts, pts[1:])) / 1000


def ruta(red: Red | None, a, b, directo=False):
    if directo or red is None:
        a, b = tuple(a), tuple(b)
        return _limpiar([a, (a[0], a[1], b[2]), (b[0], a[1], b[2]), b])
    na, qa = red.enganchar(a)
    nb, qb = red.enganchar(b)
    medio = red.camino(na, nb)
    return _limpiar(_bajante(a, qa) + medio + list(reversed(_bajante(b, qb))))


def posiciones(piezas: list[Pieza], puntos: list[dict]) -> dict:
    pos = {p.id: p.centro for p in piezas}
    for p in puntos:
        pos[p["id"]] = tuple(p["en"])
    return pos


def _norm(valor, lista):
    return next((v for v in lista if v >= valor - 1e-9), lista[-1])


def dimensionar(tipo, corriente, largo_m, tension, caida):
    """Sección por caída de tensión (ida y vuelta) e intensidad admisible; fusible ≥ 1,25·I."""
    s_caida = 2 * largo_m * corriente * RHO_CU / (caida * tension)
    fusible = _norm(1.25 * corriente, FUSIBLES)
    s = max(_norm(s_caida, SECCIONES), SECCION_MINIMA.get(tipo, 1.5))
    while ADMISIBLE[s] < fusible and s != SECCIONES[-1]:
        s = SECCIONES[SECCIONES.index(s) + 1]
    caida_real = 2 * largo_m * corriente * RHO_CU / s / tension
    return {"seccion": s, "seccion_min_caida": round(s_caida, 1), "fusible": fusible,
            "caida_pct": round(100 * caida_real, 1), "excede": ADMISIBLE[s] < fusible}


def electricidad(cfg: dict, piezas: list[Pieza]) -> dict:
    e = cfg["electricidad"]
    pos = posiciones(piezas, e["puntos"])
    red = Red(e["corredores"])
    tension = e["tension"]
    cables = []

    for c in e["principales"]:
        tramo = [c["de"]] + c.get("via", []) + [c["a"]]
        pts = []
        for x, y in zip(tramo, tramo[1:]):
            directo = x.startswith("placa_solar")  # de la placa al pasacables va por fuera, sobre el techo
            pts += ruta(red, pos[x], pos[y], directo=directo)
        pts = _limpiar(pts)
        largo = longitud(pts)
        v = tension["dc12"] if c["tipo"] == "principal" else tension[c["tipo"]]
        dim = dimensionar(c["tipo"], c["corriente"], largo, v, e["caida_maxima"][c["tipo"]])
        cables.append({**c, "largo": round(largo, 2), "corriente": c["corriente"], "puntos": pts, **dim,
                       "grupo": "principal"})

    for c in e["circuitos"]:
        cadena = [c["origen"]] + c["destinos"]
        pts = []
        for x, y in zip(cadena, cadena[1:]):
            pts += ruta(red, pos[x], pos[y])
        pts = _limpiar(pts)
        largo = longitud(pts)
        v = tension[c["tipo"]]
        corriente = c["potencia"] / v
        dim = dimensionar(c["tipo"], corriente, largo, v, e["caida_maxima"][c["tipo"]])
        wh = c.get("wh_dia", c["potencia"] * c.get("horas", 0))
        cables.append({**c, "largo": round(largo, 2), "corriente": round(corriente, 1), "puntos": pts, **dim,
                       "wh_dia": round(wh), "grupo": "circuito"})

    g = e["generacion"]
    consumo = sum(c["wh_dia"] for c in cables if c["grupo"] == "circuito")
    consumo_ac = sum(c["wh_dia"] for c in cables if c["grupo"] == "circuito" and c["tipo"] == "ac230")
    consumo_total = round(consumo + consumo_ac * 0.1 + g["inversor_espera_wh"])  # 10 % de pérdidas del inversor
    util = g["bateria_ah"] * 12.8 * g["profundidad_descarga"]
    solar = {k: round(g["placas_w"] * h * g["rendimiento_solar"]) for k, h in g["horas_sol_pico"].items()}
    alternador = round(g["alternador_a"] * 13.5 * g["horas_conduccion_dia"])
    balance = {
        "consumo_wh_dia": consumo_total,
        "bateria_util_wh": round(util),
        "dias_sin_cargar": round(util / consumo_total, 1),
        "solar_wh_dia": solar,
        "alternador_wh_dia": alternador,
        "neto_verano": solar["verano"] - consumo_total,
        "neto_invierno": solar["invierno"] - consumo_total,
        "neto_invierno_conduciendo": solar["invierno"] + alternador - consumo_total,
    }
    return {"cables": cables, "balance": balance, "puntos": e["puntos"], "posiciones": pos}


def fontaneria(cfg: dict, piezas: list[Pieza]) -> dict:
    f = cfg["fontaneria"]
    pos = posiciones(piezas, f["puntos"])
    red = Red(f["corredores"])
    tubos = []
    for t in f["tuberias"]:
        pts = ruta(red, pos[t["de"]], pos[t["a"]], directo=t.get("directo", False))
        tubos.append({**t, "puntos": pts, "largo": round(longitud(pts), 2)})
    resumen = {}
    for t in tubos:
        clave = (NOMBRES_AGUA[t["tipo"]], t["diametro"], bool(t.get("previsto")))
        resumen[clave] = resumen.get(clave, 0) + t["largo"]
    totales = [{"tipo": k[0], "diametro": k[1], "previsto": k[2], "metros": round(v, 1)} for k, v in resumen.items()]
    return {"tubos": tubos, "totales": totales, "puntos": f["puntos"], "posiciones": pos}
