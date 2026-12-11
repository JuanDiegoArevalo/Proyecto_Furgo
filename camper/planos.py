"""Planos 2D a escala (planta, alzado lateral y sección trasera) con matplotlib."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

from .modelo import ESTADOS, Pieza

COLORES = {
    "mobiliario": "#c9a36b", "textil": "#8094ad", "agua": "#2f86d6", "electricidad": "#e3a21a",
    "clima": "#d6453d", "ventanas": "#79c7e3", "exterior": "#33475b", "carroceria": "#9aa0a6",
}
ETIQUETAS = {
    "garaje_cama": "Garaje bajo cama", "sofa_izq_base": "Sofá", "sofa_der_base": "Sofá",
    "mesa_fuera": "Mesa", "cocina_lateral": "Cocina", "cocina_mampara": "Cocina",
    "deposito_limpia": "Agua 80 l", "bateria": "Batería", "inversor": "Inversor", "cuadro": "Cuadro",
    "nevera": "Nevera", "horno": "Horno", "fregadero": "Fregadero", "aguas_grises": "Grises",
    "calefaccion": "Calef.", "extension_cama_abierta": "Extensión cama", "paso_rueda_conductor": "Paso de rueda",
    "paso_rueda_copiloto": "Paso de rueda",
}
# En planta, lo que tapa desde arriba se dibuja casi transparente para ver lo que hay debajo
TAPAS = {"tablero_cama", "extension_cama", "extension_cama_abierta"}
ETIQ_PLANTA = set(ETIQUETAS) - {"cocina_mampara", "sofa_izq_base", "sofa_der_base"}
ETIQ_ALZADO = {"horno", "fregadero", "nevera", "cuadro", "deposito_limpia", "mesa_fuera", "garaje_cama",
               "extension_cama_abierta", "aguas_grises"}
# Orden de dibujo: lo de abajo primero
ORDEN = ["hueco", "obstaculo", "solido", "zona", "paso"]


def _rect(ax, a, b, p: Pieza, etiqueta=True, alfa=0.75):
    (u0, u1), (v0, v1) = a, b
    color = COLORES.get(p.capa, "#999")
    if p.tipo == "paso":
        ax.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, fill=False, ls="--", lw=1, ec="#3aa655"))
    elif p.tipo == "zona":
        ax.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, fill=False, ls=":", lw=1, ec=color))
    elif p.tipo == "obstaculo":
        ax.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, fc=color, alpha=0.45, ec="#555", lw=0.8, hatch="///"))
    elif p.tipo == "hueco":
        ax.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, fc=color, alpha=0.18, ec=color, lw=1.2))
    else:
        ax.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, fc=color, alpha=alfa, ec="#222", lw=0.6))
    if etiqueta is True and p.id in ETIQUETAS or isinstance(etiqueta, set) and p.id in etiqueta:
        ax.text((u0 + u1) / 2, (v0 + v1) / 2, ETIQUETAS[p.id], ha="center", va="center", fontsize=7, color="#111")


def _ordenadas(piezas):
    return sorted(piezas, key=lambda p: (ORDEN.index(p.tipo) if p.tipo in ORDEN else 9, p.lim[2][1]))


def dibujar(furgo, piezas: list[Pieza], analisis: dict, estado: str, ruta: str, version: str = ""):
    caja = furgo["caja"]
    L, W, H = caja["largo"], caja["ancho_suelo"], caja["alto"]
    xt = furgo["ejes"]["trasero_x"]
    cdg = analisis["pesos"]["cdg"]

    fig = plt.figure(figsize=(13, 9.2), dpi=130)
    gs = fig.add_gridspec(2, 2, width_ratios=[3.2, 1.4], height_ratios=[1.15, 1], hspace=0.28, wspace=0.12)
    ax_p = fig.add_subplot(gs[0, 0])
    ax_a = fig.add_subplot(gs[1, 0])
    ax_s = fig.add_subplot(gs[:, 1])

    interiores = [p for p in piezas if p.capa != "exterior"]

    # Planta (vista desde arriba; mampara a la izquierda, conductor abajo)
    ax_p.add_patch(Rectangle((0, 0), L, W, fill=False, lw=1.6, ec="#222"))
    for p in _ordenadas([q for q in interiores if q.tipo != "zona"]):
        (x0, x1), (y0, y1), _ = p.lim
        tapa = p.capa == "textil" or p.id in TAPAS
        _rect(ax_p, (x0, x1), (y0, y1), p, etiqueta=ETIQ_PLANTA, alfa=0.12 if tapa else 0.7)
    ax_p.axvline(xt, color="#b33", ls="-.", lw=1)
    ax_p.text(xt + 15, W + 40, "eje trasero (estimado)", color="#b33", fontsize=7.5)
    ax_p.plot(cdg[0], cdg[1], marker="o", ms=8, mfc="none", mec="#b33", mew=1.6)
    ax_p.text(cdg[0] + 40, cdg[1] - 70, "CdG conversión", color="#b33", fontsize=7.5)
    ax_p.text(-30, W / 2, "mampara", rotation=90, ha="right", va="center", fontsize=8)
    ax_p.text(L + 30, W / 2, "puertas traseras", rotation=90, ha="left", va="center", fontsize=8)
    ax_p.text(L / 2, -95, "pared del conductor", ha="center", fontsize=8)
    ax_p.text(L / 2, W + 95, "pared del copiloto (corredera delante)", ha="center", fontsize=8)
    ax_p.set_xlim(-180, L + 200)
    ax_p.set_ylim(-170, W + 170)
    ax_p.set_aspect("equal")
    ax_p.set_title("Planta", loc="left", fontsize=11, fontweight="bold")

    # Alzado lateral visto desde el conductor
    ax_a.add_patch(Rectangle((0, 0), L, H, fill=False, lw=1.6, ec="#222"))
    for p in _ordenadas([q for q in interiores if q.tipo != "paso"]):
        (x0, x1), _, (z0, z1) = p.lim
        _rect(ax_a, (x0, x1), (z0, z1), p, etiqueta=ETIQ_ALZADO)
    ax_a.axvline(xt, color="#b33", ls="-.", lw=1)
    ax_a.plot(cdg[0], cdg[2], marker="o", ms=8, mfc="none", mec="#b33", mew=1.6)
    ax_a.set_xlim(-180, L + 200)
    ax_a.set_ylim(-80, H + 120)
    ax_a.set_aspect("equal")
    ax_a.set_title("Alzado lateral (visto desde el conductor)", loc="left", fontsize=11, fontweight="bold")

    # Sección vista desde las puertas traseras
    perfil = sorted(caja["perfil"], key=lambda q: q["z"])
    c = W / 2
    pts = [(c - q["ancho"] / 2, q["z"]) for q in perfil] + [(c + q["ancho"] / 2, q["z"]) for q in reversed(perfil)]
    ax_s.add_patch(Polygon(pts, closed=True, fill=False, lw=1.6, ec="#222"))
    for p in _ordenadas([q for q in interiores if q.tipo not in ("paso", "zona")]):
        _, (y0, y1), (z0, z1) = p.lim
        _rect(ax_s, (y0, y1), (z0, z1), p, etiqueta=False)
    ax_s.plot(cdg[1], cdg[2], marker="o", ms=8, mfc="none", mec="#b33", mew=1.6)
    ax_s.text(0, -60, "conductor", fontsize=8)
    ax_s.text(W, -60, "copiloto", fontsize=8, ha="right")
    ax_s.set_xlim(-120, W + 120)
    ax_s.set_ylim(-100, H + 120)
    ax_s.set_aspect("equal")
    ax_s.set_title("Sección (desde atrás)", loc="left", fontsize=11, fontweight="bold")

    for ax in (ax_p, ax_a, ax_s):
        ax.tick_params(labelsize=7)
        ax.grid(color="#ddd", lw=0.5)
        ax.set_axisbelow(True)

    pe = analisis["pesos"]
    fig.suptitle(f"Crafter camper · distribución v{version} · {ESTADOS[estado]}", x=0.06, ha="left", fontsize=13,
                 fontweight="bold")
    fig.text(0.06, 0.935,
             f"Medidas en mm · conversión ≈ {pe['masa_conversion']} kg (+{pe['carga_eje_delantero']} kg eje delantero, "
             f"+{pe['carga_eje_trasero']} kg eje trasero) · margen de carga útil ≈ {pe['margen']} kg",
             fontsize=9, color="#444")
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
