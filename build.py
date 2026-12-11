"""Regenera todo a partir de config/: planos PNG, informe y visor 3D.

Uso:
  python build.py                                   regenera out/ y sitio/actual
  python build.py --archivar --nota "qué cambió"    además guarda la versión en sitio/versiones/
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from camper.analisis import analizar
from camper.modelo import ESTADOS, cargar, escena
from camper.planos import dibujar
from camper.sitio import construir
from camper.visor import generar

RAIZ = Path(__file__).parent
OUT = RAIZ / "out"


def informe(furgo, version, analisis) -> str:
    lineas = [f"# Informe de la distribución v{version}", ""]
    for e, titulo in ESTADOS.items():
        a = analisis[e]
        pe = a["pesos"]
        lineas += [f"## {titulo}", "",
                   f"- Masa de la conversión: {pe['masa_conversion']} kg "
                   f"(+{pe['carga_eje_delantero']} kg eje delantero, +{pe['carga_eje_trasero']} kg eje trasero)",
                   f"- Carga útil disponible: {pe['carga_util_disponible']} kg; pasajeros extra y equipaje: "
                   f"{pe['pasajeros_y_equipaje']} kg; **margen: {pe['margen']} kg**",
                   f"- Centro de gravedad de la conversión (X, Y, Z): {pe['cdg']} mm; desvío lateral "
                   f"{pe['desvio_lateral_mm']} mm (negativo = hacia el conductor)", ""]
        if "eje_trasero_total" in pe:
            lineas.insert(-1, f"- Ejes con la furgo pesada: delantero {pe['eje_delantero_total']} kg, "
                              f"trasero {pe['eje_trasero_total']} kg")
        lineas += ["| Medida | Valor |", "| --- | --- |"] + [f"| {k} | {v} |" for k, v in a["medidas"]] + [""]
        lineas += ["| Mueble | Litros brutos | Litros libres |", "| --- | --- | --- |"]
        lineas += [f"| {s['mueble']} | {s['bruto_l']} | {s['libre_l']} |" for s in a["espacios"]] + [""]
        lineas += ["Avisos:", ""] + ([f"- {x['texto']}" for x in a["avisos"]] or ["- Ninguno"]) + [""]
    return "\n".join(lineas)


def main():
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("--archivar", action="store_true", help="guarda esta versión en el historial de la web")
    args.add_argument("--nota", default="", help="qué cambió en esta versión")
    opts = args.parse_args()
    OUT.mkdir(exist_ok=True)
    furgo, dist = cargar(RAIZ / "config")
    version = str(dist.get("version", "0"))
    escenas = {e: escena(furgo, dist, e) for e in ESTADOS}
    analisis = {e: analizar(furgo, dist, escenas[e]) for e in ESTADOS}
    for e in ESTADOS:
        dibujar(furgo, escenas[e], analisis[e], e, OUT / f"planos_{e}.png")
    (OUT / "informe.md").write_text(informe(furgo, version, analisis), encoding="utf-8")
    (OUT / "analisis.json").write_text(json.dumps(analisis, ensure_ascii=False, indent=2), encoding="utf-8")
    generar(furgo, version, escenas, analisis, OUT / "visor.html")
    for e in ESTADOS:
        pe = analisis[e]["pesos"]
        print(f"{ESTADOS[e]}: {pe['masa_conversion']} kg, margen {pe['margen']} kg, "
              f"{len(analisis[e]['avisos'])} avisos")
    sitio = construir(RAIZ, OUT, version, analisis, opts.archivar, opts.nota)
    print(f"Listo: {OUT} y {sitio}")


if __name__ == "__main__":
    main()
