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
    "exterior": "Placas solares",
}
FUENTES = {"diseño": "vuestro diseño", "propuesta": "propuesta", "medido": "medido"}


def _pieza(p: Pieza) -> dict:
    return {
        "id": p.id, "nombre": p.nombre, "capa": p.capa, "tipo": p.tipo, "lim": [list(r) for r in p.lim],
        "masa": p.masa, "fuente": FUENTES.get(p.fuente, p.fuente), "nota": p.nota,
        "etiqueta": ETIQUETAS.get(p.id, ""),
    }


def generar(furgo, version: str, escenas: dict, analisis: dict, ruta: str | Path):
    caja = furgo["caja"]
    datos = {
        "version": version,
        "generado": date.today().strftime("%d/%m/%Y"),
        "caja": {"largo": caja["largo"], "ancho": caja["ancho_suelo"], "alto": caja["alto"],
                 "perfil": caja["perfil"], "eje_trasero": furgo["ejes"]["trasero_x"]},
        "colores": COLORES,
        "nombres_capa": NOMBRES_CAPA,
        "nombres_estado": {"salon": "Modo salón", "cama": "Modo cama"},
        "estados": {e: {"piezas": [_pieza(p) for p in escenas[e]], "analisis": analisis[e]} for e in ESTADOS},
    }
    plantilla = (Path(__file__).parent / "visor_plantilla.html").read_text(encoding="utf-8")
    blob = json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")
    Path(ruta).write_text(plantilla.replace("/*__DATOS__*/", blob), encoding="utf-8")
