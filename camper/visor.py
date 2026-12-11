"""Genera el visor 3D (un único HTML sin dependencias) con los datos de ambos estados."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from .modelo import ESTADOS, Pieza
from .planos import COLORES, ETIQUETAS

NOMBRES_CAPA = {
    "carroceria": "Carrocería y zonas", "mobiliario": "Mobiliario", "textil": "Colchones y cojines",
    "agua": "Agua", "electricidad": "Electricidad", "clima": "Calefacción", "ventanas": "Ventanas",
    "exterior": "Placas solares", "cableado": "Cableado", "tuberias": "Tuberías",
}
FUENTES = {"diseño": "vuestro diseño", "propuesta": "propuesta", "medido": "medido"}


def _pieza(p: Pieza) -> dict:
    return {
        "id": p.id, "nombre": p.nombre, "capa": p.capa, "tipo": p.tipo, "lim": [list(r) for r in p.lim],
        "masa": p.masa, "fuente": FUENTES.get(p.fuente, p.fuente), "nota": p.nota,
        "etiqueta": ETIQUETAS.get(p.id, ""),
    }


def _rutas(inst):
    if not inst:
        return []
    from .instalaciones import COLORES_AGUA, COLORES_ELEC
    out = []
    for c in inst["electricidad"]["cables"]:
        out.append({"capa": "cableado", "id": c["id"], "nombre": c["nombre"], "color": COLORES_ELEC[c["tipo"]],
                    "puntos": c["puntos"], "previsto": False,
                    "info": f"{c['largo']} m · {c['seccion']} mm² · fusible {c['fusible']} A"})
    for t in inst["fontaneria"]["tubos"]:
        out.append({"capa": "tuberias", "id": t["id"], "nombre": t["nombre"], "color": COLORES_AGUA[t["tipo"]],
                    "puntos": t["puntos"], "previsto": bool(t.get("previsto")),
                    "info": f"{t['largo']} m · Ø{t['diametro']} mm"})
    for capa, clave in (("cableado", "electricidad"), ("tuberias", "fontaneria")):
        for q in inst[clave]["puntos"]:
            out.append({"capa": capa, "id": q["id"], "nombre": q["nombre"], "punto": q["en"],
                        "color": "#e3a21a" if capa == "cableado" else "#2f86d6", "info": q.get("nota", "")})
    return out


def generar(furgo, version: str, escenas: dict, analisis: dict, ruta: str | Path, inst: dict | None = None):
    caja = furgo["caja"]
    datos = {
        "version": version,
        "generado": date.today().strftime("%d/%m/%Y"),
        "caja": {"largo": caja["largo"], "ancho": caja["ancho_suelo"], "alto": caja["alto"],
                 "perfil": caja["perfil"], "eje_trasero": furgo["ejes"]["trasero_x"]},
        "colores": {**COLORES, "cableado": "#e3a21a", "tuberias": "#2f86d6"},
        "rutas": _rutas(inst),
        "nombres_capa": NOMBRES_CAPA,
        "nombres_estado": {"salon": "Modo salón", "cama": "Modo cama"},
        "estados": {e: {"piezas": [_pieza(p) for p in escenas[e]], "analisis": analisis[e]} for e in ESTADOS},
    }
    plantilla = (Path(__file__).parent / "visor_plantilla.html").read_text(encoding="utf-8")
    blob = json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")
    Path(ruta).write_text(plantilla.replace("/*__DATOS__*/", blob), encoding="utf-8")
