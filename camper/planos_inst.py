"""Planos de instalaciones: solo electricidad o solo fontanería, más el esquema unifilar y el hidráulico."""
from __future__ import annotations

from math import sqrt

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle

from .instalaciones import COLORES_AGUA, COLORES_ELEC, NOMBRES_AGUA, NOMBRES_ELEC
from .modelo import Pieza
from .planos import ETIQUETAS

CORTOS = {**ETIQUETAS, "placa_solar_1": "Placa 1 (techo)", "placa_solar_2": "Placa 2 (techo)",
          "bomba_agua": "Bomba", "deposito_limpia": "Agua 80 l"}


def _fmt(v):
    return f"{v:g}".replace(".", ",")


def _fondo(ax, furgo, piezas, vista):
    """Carrocería y muebles como contorno gris: el plano solo destaca la instalación."""
    L, W, H = furgo["caja"]["largo"], furgo["caja"]["ancho_suelo"], furgo["caja"]["alto"]
    if vista == "planta":
        ax.add_patch(Rectangle((0, 0), L, W, fill=False, lw=1.6, ec="#222"))
    else:
        ax.add_patch(Rectangle((0, 0), L, H, fill=False, lw=1.6, ec="#222"))
    for p in piezas:
        (x0, x1), (y0, y1), (z0, z1) = p.lim
        v0, v1 = (y0, y1) if vista == "planta" else (z0, z1)
        if p.tipo == "obstaculo":
            ax.add_patch(Rectangle((x0, v0), x1 - x0, v1 - v0, fc="#ddd", ec="#aaa", lw=0.6, hatch="///"))
        elif p.capa in ("mobiliario", "textil") and p.tipo in ("hueco", "solido"):
            ax.add_patch(Rectangle((x0, v0), x1 - x0, v1 - v0, fill=False, ec="#c8c8c8", lw=0.7))
    xt = furgo["ejes"]["trasero_x"]
    ax.axvline(xt, color="#bbb", ls="-.", lw=0.8)


def _equipos(ax, piezas, capas, vista, color):
    for p in piezas:
        if p.capa not in capas or p.tipo != "solido":
            continue
        (x0, x1), (y0, y1), (z0, z1) = p.lim
        v0, v1 = (y0, y1) if vista == "planta" else (z0, z1)
        if p.capa == "exterior":
            if vista == "planta":
                ax.add_patch(Rectangle((x0, v0), x1 - x0, v1 - v0, fill=False, ec="#16a085", lw=1, ls="--"))
                ax.text(x0 + 40, v1 - 60, CORTOS.get(p.id, p.nombre), fontsize=6.5, color="#16a085", va="top")
            continue
        ax.add_patch(Rectangle((x0, v0), x1 - x0, v1 - v0, fc=color, alpha=0.35, ec="#333", lw=0.7))
        ax.text((x0 + x1) / 2, (v0 + v1) / 2, CORTOS.get(p.id, p.nombre.split(" (")[0]), ha="center", va="center",
                fontsize=6.5, color="#111")


def _puntos(ax, puntos, vista, color):
    for p in puntos:
        x, y, z = p["en"]
        v = y if vista == "planta" else z
        ax.plot(x, v, marker="o", ms=5, mfc="white", mec=color, mew=1.5, zorder=6)


def _rutas(ax, items, colores, vista, etiqueta=True):
    for it in items:
        xs = [p[0] for p in it["puntos"]]
        vs = [p[1] if vista == "planta" else p[2] for p in it["puntos"]]
        lw = 0.9 + 0.32 * sqrt(it.get("seccion", 4)) if "seccion" in it else 1.8
        ls = (0, (4, 3)) if it.get("previsto") else "-"
        ax.plot(xs, vs, color=colores[it["tipo"]], lw=lw, ls=ls, solid_capstyle="round", zorder=5, alpha=0.9)
        if etiqueta:
            k = len(xs) // 2
            ax.text(xs[k], vs[k], it["id"], fontsize=6.5, color=colores[it["tipo"]], fontweight="bold",
                    ha="center", va="center", zorder=7,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=colores[it["tipo"]], lw=0.6))


def _tabla(ax, cabecera, filas, titulo):
    ax.axis("off")
    ax.set_title(titulo, loc="left", fontsize=11, fontweight="bold")
    t = ax.table(cellText=filas, colLabels=cabecera, loc="upper left", cellLoc="left", colLoc="left")
    t.auto_set_font_size(False)
    t.set_fontsize(7)
    t.scale(1, 1.25)
    for (r, _), c in t.get_celld().items():
        c.set_edgecolor("#ddd")
        if r == 0:
            c.set_text_props(fontweight="bold")
            c.set_facecolor("#f2f2f2")
    t.auto_set_column_width(list(range(len(cabecera))))


def plano(furgo, piezas: list[Pieza], datos: dict, tipo: str, version: str, ruta: str):
    L, W, H = furgo["caja"]["largo"], furgo["caja"]["ancho_suelo"], furgo["caja"]["alto"]
    elec = tipo == "electricidad"
    items = datos["cables"] if elec else datos["tubos"]
    colores = COLORES_ELEC if elec else COLORES_AGUA
    nombres = NOMBRES_ELEC if elec else NOMBRES_AGUA
    capas = {"electricidad", "clima", "exterior"} if elec else {"agua"}
    color_eq = "#e3a21a" if elec else "#2f86d6"
    interiores = [p for p in piezas if p.capa != "exterior"]

    fig = plt.figure(figsize=(15, 9.6), dpi=130)
    gs = fig.add_gridspec(2, 2, width_ratios=[2.6, 1.5], height_ratios=[1.1, 1], hspace=0.25, wspace=0.08)
    ax_p, ax_a, ax_t = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[:, 1])

    for ax, vista in ((ax_p, "planta"), (ax_a, "alzado")):
        _fondo(ax, furgo, interiores, vista)
        _equipos(ax, piezas if vista == "planta" else interiores, capas, vista, color_eq)
        _rutas(ax, items, colores, vista, etiqueta=vista == "planta")
        _puntos(ax, datos["puntos"], vista, color_eq)
        ax.set_aspect("equal")
        ax.tick_params(labelsize=7)
        ax.grid(color="#eee", lw=0.5)
        ax.set_axisbelow(True)
        ax.set_xlim(-600 if elec else -150, L + 150)
    ax_p.set_ylim(-150, W + 150)
    ax_a.set_ylim(-120, H + 180)
    ax_p.set_title("Planta (mampara a la izquierda, conductor abajo)", loc="left", fontsize=11, fontweight="bold")
    ax_a.set_title("Alzado lateral (visto desde el conductor)", loc="left", fontsize=11, fontweight="bold")
    if elec:
        ax_p.text(-300, W / 2, "cabina", ha="center", va="center", fontsize=8, color="#888", rotation=90)

    usados = sorted({it["tipo"] for it in items}, key=list(colores).index)
    leyenda = [Line2D([0], [0], color=colores[t], lw=2.5, ls="--" if t == "caliente" else "-", label=nombres[t])
               for t in usados]
    leyenda.append(Line2D([0], [0], marker="o", ls="", mfc="white", mec=color_eq, mew=1.5, label="Punto de uso"))
    ax_p.legend(handles=leyenda, loc="upper center", bbox_to_anchor=(0.5, -0.04), ncol=len(leyenda),
                fontsize=8, frameon=False)

    if elec:
        filas = [[c["id"], c["nombre"][:30], _fmt(c["largo"]), _fmt(c["corriente"]), _fmt(c["seccion"]),
                  _fmt(c["fusible"]), _fmt(c["caida_pct"])] for c in items]
        _tabla(ax_t, ["Id", "Cable", "m", "A", "mm²", "Fus. A", "ΔV %"], filas, "Cables y protecciones")
        b = datos["balance"]
        ax_t.text(0, 0.02,
                  f"Consumo estimado: {b['consumo_wh_dia']} Wh/día · batería útil {b['bateria_util_wh']} Wh "
                  f"({_fmt(b['dias_sin_cargar'])} días sin cargar)\n"
                  f"Solar: {b['solar_wh_dia']['verano']} Wh/día en verano, {b['solar_wh_dia']['invierno']} en invierno · "
                  f"alternador {b['alternador_wh_dia']} Wh por hora de conducción\n"
                  "Secciones orientativas (cobre, ida y vuelta). Contrastar con los manuales de cada equipo.",
                  transform=ax_t.transAxes, fontsize=7.5, color="#333", va="bottom")
    else:
        filas = [[t["id"], t["nombre"][:30], NOMBRES_AGUA[t["tipo"]].split(" (")[0], f"Ø{t['diametro']}",
                  _fmt(t["largo"]), "sí" if t.get("previsto") else ""] for t in items]
        _tabla(ax_t, ["Id", "Tramo", "Tipo", "mm", "m", "Previsto"], filas, "Tuberías")
        tot = "\n".join(f"{r['tipo']} Ø{r['diametro']}{' (previsto)' if r['previsto'] else ''}: {_fmt(r['metros'])} m"
                        for r in datos["totales"])
        ax_t.text(0, 0.02, "Metros por tipo:\n" + tot, transform=ax_t.transAxes, fontsize=7.5, color="#333",
                  va="bottom")

    titulo = "Instalación eléctrica" if elec else "Fontanería"
    fig.suptitle(f"Crafter camper · {titulo} · propuesta v{version}", x=0.05, ha="left", fontsize=13,
                 fontweight="bold")
    fig.text(0.05, 0.935, "Medidas en mm. Muebles en gris como referencia; los recorridos van por las cavidades de "
             "las paredes, el techo y el zócalo de los muebles.", fontsize=9, color="#444")
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)


def _caja(ax, x, y, texto, color, w=1.45, h=0.62, fs=8):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc=color, ec="#333", lw=0.9, zorder=3))
    ax.text(x, y, texto, ha="center", va="center", fontsize=fs, zorder=4)


def _linea(ax, a, b, color, etiqueta="", ls="-", lw=2, lado="centro"):
    (x0, y0), (x1, y1) = a, b
    xm = (x0 + x1) / 2
    ax.plot([x0, xm, xm, x1], [y0, y0, y1, y1], color=color, lw=lw, ls=ls, zorder=2, solid_joinstyle="round")
    if etiqueta:
        if y0 == y1:
            x, y, ha, va = (x0 + x1) / 2, y0 + 0.07, "center", "bottom"
        else:
            x, y = xm + (0.06 if lado == "derecha" else -0.06 if lado == "izquierda" else 0), (y0 + y1) / 2
            ha, va = {"derecha": "left", "izquierda": "right"}.get(lado, "center"), "center"
        ax.text(x, y, etiqueta, fontsize=6.8, color=color, ha=ha, va=va, zorder=5,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9))


def unifilar(cfg: dict, datos: dict, version: str, ruta: str):
    e = cfg["electricidad"]
    nodos = e["esquema"]
    cables = {c["id"]: c for c in datos["cables"]}
    sx, sy = 2.1, 1.0
    P = {k: (v["pos"][0] * sx, -v["pos"][1] * sy) for k, v in nodos.items()}

    fig, ax = plt.subplots(figsize=(14, 7.6), dpi=130)
    for a, b, cid, tipo in e["enlaces_esquema"]:
        c = cables.get(cid)
        etiq = f"{cid} · {_fmt(c['seccion'])} mm² · {_fmt(c['fusible'])} A" if c else cid
        _linea(ax, P[a], P[b], COLORES_ELEC[tipo], etiq, lw=1.2 + 0.25 * sqrt(c["seccion"]) if c else 2,
               lado="derecha")
    for k, (x, y) in P.items():
        _caja(ax, x, y, nodos[k]["nombre"], "#fff6d9" if k == "bateria" else "#f4f6fa",
              h=0.82 if k == "bateria" else 0.62)

    circ = [c for c in datos["cables"] if c["grupo"] == "circuito"]
    dc = [c for c in circ if c["tipo"] == "dc12"]
    ac = [c for c in circ if c["tipo"] == "ac230"]
    xc = 4 * sx + 0.3
    for grupo, origen, y0 in ((dc, "fusibles_12v", P["fusibles_12v"][1] + 1.2), (ac, "cuadro_230v", P["cuadro_230v"][1] + 0.55)):
        for i, c in enumerate(grupo):
            y = y0 - i * 0.42
            _linea(ax, P[origen], (xc - 0.95, y), COLORES_ELEC[c["tipo"]], lw=1.1)
            ax.text(xc - 0.9, y, f"{c['id']} {c['nombre']}", fontsize=7.5, va="center")
            ax.text(xc + 1.55, y, f"{_fmt(c['seccion'])} mm² · {_fmt(c['fusible'])} A · {_fmt(c['largo'])} m",
                    fontsize=7, va="center", color="#555")
    ax.set_xlim(-0.9, xc + 3.0)
    ax.set_ylim(-4.9, 1.3)
    ax.axis("off")
    b = datos["balance"]
    ax.set_title(f"Esquema unifilar · propuesta v{version}", loc="left", fontsize=13, fontweight="bold")
    ax.text(-0.85, -4.75, f"Consumo estimado {b['consumo_wh_dia']} Wh/día · batería útil {b['bateria_util_wh']} Wh · "
            f"{_fmt(b['dias_sin_cargar'])} días sin cargar · solar {b['solar_wh_dia']['verano']} Wh/día (verano), "
            f"{b['solar_wh_dia']['invierno']} Wh/día (invierno). Secciones orientativas: contrastar con los manuales.",
            fontsize=8, color="#444")
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)


def hidraulico(cfg: dict, datos: dict, version: str, ruta: str):
    f = cfg["fontaneria"]
    nodos = f["esquema"]
    sx, sy = 1.9, 1.0
    P = {k: (v["pos"][0] * sx, -v["pos"][1] * sy) for k, v in nodos.items()}
    fig, ax = plt.subplots(figsize=(14, 5.6), dpi=130)
    for t in datos["tubos"]:
        if t["de"] in P and t["a"] in P:
            _linea(ax, P[t["de"]], P[t["a"]], COLORES_AGUA[t["tipo"]],
                   f"{t['id']} · Ø{t['diametro']} · {_fmt(t['largo'])} m", ls="--" if t.get("previsto") else "-",
                   lado="derecha" if t["tipo"] == "caliente" else "izquierda")
    if "grifo_cocina" in P and "fregadero" in P:
        _linea(ax, P["grifo_cocina"], P["fregadero"], "#999", "", ls=":")
    for k, (x, y) in P.items():
        color = {"deposito_limpia": "#dcecfb", "aguas_grises": "#efe5df", "termo": "#fbe3e1"}.get(k, "#f4f6fa")
        _caja(ax, x, y, nodos[k]["nombre"], color, w=1.35, h=0.6)
    xs = [p[0] for p in P.values()]
    ys = [p[1] for p in P.values()]
    ax.set_xlim(min(xs) - 0.9, max(xs) + 0.9)
    ax.set_ylim(min(ys) - 0.7, max(ys) + 0.6)
    ax.axis("off")
    leyenda = [Line2D([0], [0], color=c, lw=2.5, ls="--" if k == "caliente" else "-", label=NOMBRES_AGUA[k])
               for k, c in COLORES_AGUA.items() if k != "venteo"]
    ax.legend(handles=leyenda, loc="lower left", fontsize=8, frameon=False, ncol=4)
    ax.set_title(f"Esquema de fontanería · propuesta v{version}", loc="left", fontsize=13, fontweight="bold")
    fig.savefig(ruta, bbox_inches="tight")
    plt.close(fig)
