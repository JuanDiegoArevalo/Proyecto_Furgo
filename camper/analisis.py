"""Cálculos sobre la escena: choques, piezas fuera de la caja, pesos por eje y espacio útil."""
from __future__ import annotations

from itertools import combinations
from math import dist

from .modelo import Pieza, ancho_en

CAPAS_FUERA = {"exterior", "ventanas"}  # pueden sobresalir de la caja interior


def _solape(a: Pieza, b: Pieza, tol: float = 1.0) -> float:
    """Volumen (litros) en que se solapan dos cajas; 0 si solo se tocan."""
    vol = 1.0
    for (a0, a1), (b0, b1) in zip(a.lim, b.lim):
        d = min(a1, b1) - max(a0, b0)
        if d <= tol:
            return 0.0
        vol *= d
    return vol / 1e6


def _relacionadas(a: Pieza, b: Pieza) -> bool:
    return a.dentro_de == b.id or b.dentro_de == a.id


def choques(piezas: list[Pieza]) -> list[dict]:
    avisos = []
    for a, b in combinations(piezas, 2):
        if _relacionadas(a, b):
            continue
        tipos = {a.tipo, b.tipo}
        if "zona" in tipos:
            continue
        if "paso" in tipos:
            otra = b if a.tipo == "paso" else a
            if otra.tipo in ("paso", "obstaculo") or otra.capa in CAPAS_FUERA:
                continue
            motivo = "invade una zona de paso"
        elif tipos == {"hueco"}:
            motivo = "dos muebles ocupan el mismo sitio"
        elif "hueco" in tipos:
            continue  # una pieza dentro de un mueble es normal
        elif "obstaculo" in tipos:
            if tipos == {"obstaculo"}:
                continue
            motivo = "choca con la carrocería"
        else:
            motivo = "dos piezas chocan"
        litros = _solape(a, b)
        if litros > 0:
            avisos.append({"tipo": "choque", "a": a.nombre, "b": b.nombre, "litros": round(litros, 1),
                           "texto": f"{a.nombre} y {b.nombre}: {motivo} ({litros:.1f} l de solape)"})
    return avisos


def fuera_de_caja(furgo, piezas: list[Pieza]) -> list[dict]:
    caja = furgo["caja"]
    centro_y = caja["ancho_suelo"] / 2
    panel = caja["panelado_por_lado"]
    avisos = []
    for p in piezas:
        if p.tipo in ("obstaculo", "paso", "zona") or p.capa in CAPAS_FUERA:
            continue
        (x0, x1), (y0, y1), (z0, z1) = p.lim
        problemas = []
        if x0 < -1 or x1 > caja["largo"] + 1:
            problemas.append("se sale a lo largo")
        if z0 < -1 or z1 > caja["alto"] + 1:
            problemas.append("se sale en altura")
        alturas = [z0, z1] + [q["z"] for q in caja["perfil"] if z0 < q["z"] < z1]
        ancho_min = min(ancho_en(furgo, z) for z in alturas)
        pared_izq = centro_y - ancho_min / 2 + panel
        pared_der = centro_y + ancho_min / 2 - panel
        if y0 < pared_izq - 1 or y1 > pared_der + 1:
            problemas.append(f"no cabe a lo ancho a esa altura (hueco entre paneles {ancho_min - 2 * panel:.0f} mm)")
        for pr in problemas:
            avisos.append({"tipo": "fuera", "a": p.nombre, "texto": f"{p.nombre}: {pr}"})
    return avisos


def pesos(furgo, dist_cfg, piezas: list[Pieza]) -> dict:
    ejes = furgo["ejes"]
    xt = ejes["trasero_x"]
    xd = xt - ejes["batalla"]
    fm = furgo["masas_ficha"]
    gente = furgo["personas"]

    elementos = [(p.nombre, p.masa, p.centro) for p in piezas if p.masa > 0]
    elementos += [(m["nombre"], m["masa"], tuple(m["cdg"])) for m in dist_cfg.get("masas_repartidas", []) if m["masa"] > 0]

    total = sum(m for _, m, _ in elementos)
    cdg = tuple(sum(m * c[i] for _, m, c in elementos) / total for i in range(3))
    tras = sum(m * (c[0] - xd) / ejes["batalla"] for _, m, c in elementos)
    dela = total - tras

    disponible = fm["mma"] - fm["orden_marcha"]
    pasajeros = (gente["viajan"] - 1) * gente["masa_media"]  # el conductor ya va en la masa en orden de marcha
    usado = total + pasajeros + gente["equipaje"]
    res = {
        "masa_conversion": round(total),
        "cdg": [round(v) for v in cdg],
        "carga_eje_delantero": round(dela),
        "carga_eje_trasero": round(tras),
        "carga_util_disponible": disponible,
        "pasajeros_y_equipaje": pasajeros + gente["equipaje"],
        "margen": round(disponible - usado),
        "desvio_lateral_mm": round(cdg[1] - furgo["caja"]["ancho_suelo"] / 2),
        "elementos": sorted(([n, round(m, 1)] for n, m, _ in elementos), key=lambda e: -e[1]),
    }
    if fm.get("vacio_eje_delantero") and fm.get("vacio_eje_trasero"):
        res["eje_delantero_total"] = round(fm["vacio_eje_delantero"] + dela)
        res["eje_trasero_total"] = round(fm["vacio_eje_trasero"] + tras)
    return res


def espacios(piezas: list[Pieza]) -> list[dict]:
    """Litros libres en cada mueble hueco, descontando lo que hay dentro y los pasos de rueda."""
    huecos = [p for p in piezas if p.tipo == "hueco"]
    out = []
    for h in huecos:
        dentro = [p for p in piezas if p.dentro_de == h.id]
        obst = [p for p in piezas if p.tipo == "obstaculo"]
        ocupado = sum(_solape(h, p, tol=0) for p in dentro + obst)
        out.append({"mueble": h.nombre, "bruto_l": round(h.litros), "libre_l": round(max(h.litros - ocupado, 0)),
                    "contiene": [p.nombre for p in dentro]})
    return out


def medidas_clave(furgo, piezas: list[Pieza]) -> list[list[str]]:
    by = {p.id: p for p in piezas}
    alto = furgo["caja"]["alto"]
    filas = []
    if "sofa_izq_base" in by and "sofa_der_base" in by:
        pas = by["sofa_der_base"].lim[1][0] - by["sofa_izq_base"].lim[1][1]
        filas.append(["Pasillo entre sofás", f"{pas} mm"])
    colchones = [p for p in piezas if p.id.startswith("colchon") and p.dentro_de is None]
    if colchones:
        x0 = min(p.lim[0][0] for p in colchones)
        x1 = max(p.lim[0][1] for p in colchones)
        y0 = min(p.lim[1][0] for p in colchones)
        y1 = max(p.lim[1][1] for p in colchones)
        top = max(p.lim[2][1] for p in colchones)
        filas.append(["Cama", f"{x1 - x0} × {y1 - y0} mm"])
        filas.append(["Altura libre sentado en la cama", f"{alto - top} mm"])
    if "cocina_lateral" in by:
        filas.append(["Frente de cocina (pared conductor)", f"{by['cocina_lateral'].caja[3]} mm"])
    if "bateria" in by and "inversor" in by:
        d = dist(by["bateria"].centro, by["inversor"].centro)
        filas.append(["Distancia batería–inversor (centros)", f"{d / 1000:.2f} m"])
    if "deposito_limpia" in by:
        d = furgo["caja"]["largo"] - by["deposito_limpia"].centro[0]
        filas.append(["Depósito a puertas traseras (ducha)", f"{d / 1000:.2f} m"])
    return filas


def analizar(furgo, dist_cfg, piezas: list[Pieza]) -> dict:
    return {
        "avisos": choques(piezas) + fuera_de_caja(furgo, piezas),
        "pesos": pesos(furgo, dist_cfg, piezas),
        "espacios": espacios(piezas),
        "medidas": medidas_clave(furgo, piezas),
    }
