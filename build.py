"""Regenera todo a partir de config/: planos PNG, informe y visor 3D.

Uso:
  python build.py                                   regenera out/ y sitio/actual
  python build.py --archivar --nota "qué cambió"    además guarda la versión en sitio/versiones/
"""
from __future__ import annotations

import argparse
import json

import yaml
from pathlib import Path

from camper.analisis import analizar
from camper.modelo import ESTADOS, cargar, escena
from camper.instalaciones import electricidad, fontaneria
from camper.planos import dibujar
from camper.planos_inst import hidraulico, plano, unifilar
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


def informe_inst(inst) -> str:
    e, f = inst["electricidad"], inst["fontaneria"]
    b = e["balance"]
    out = ["", "## Instalación eléctrica", "",
           "| Id | Cable | Largo (m) | Corriente (A) | Sección (mm²) | Fusible (A) | Caída (%) |",
           "| --- | --- | --- | --- | --- | --- | --- |"]
    out += [f"| {c['id']} | {c['nombre']} | {c['largo']} | {c['corriente']} | {c['seccion']} | {c['fusible']} | "
            f"{c['caida_pct']} |" for c in e["cables"]]
    out += ["", f"- Consumo estimado: {b['consumo_wh_dia']} Wh/día; batería útil {b['bateria_util_wh']} Wh "
            f"({b['dias_sin_cargar']} días sin cargar)",
            f"- Solar: {b['solar_wh_dia']['verano']} Wh/día en verano y {b['solar_wh_dia']['invierno']} en invierno; "
            f"alternador {b['alternador_wh_dia']} Wh por hora de conducción",
            f"- Balance diario: verano {b['neto_verano']:+} Wh; invierno {b['neto_invierno']:+} Wh; "
            f"invierno conduciendo 1 h {b['neto_invierno_conduciendo']:+} Wh", "",
            "## Fontanería", "", "| Id | Tramo | Tipo | Ø (mm) | Largo (m) | Previsto |", "| --- | --- | --- | --- | --- | --- |"]
    out += [f"| {t['id']} | {t['nombre']} | {t['tipo']} | {t['diametro']} | {t['largo']} | "
            f"{'sí' if t.get('previsto') else ''} |" for t in f["tubos"]]
    return "\n".join(out) + "\n"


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
        dibujar(furgo, escenas[e], analisis[e], e, OUT / f"planos_{e}.png", version)
    (OUT / "informe.md").write_text(informe(furgo, version, analisis), encoding="utf-8")
    (OUT / "analisis.json").write_text(json.dumps(analisis, ensure_ascii=False, indent=2), encoding="utf-8")
    inst = None
    ruta_inst = RAIZ / "config" / "instalaciones.yaml"
    if ruta_inst.exists():
        cfg = yaml.safe_load(ruta_inst.read_text(encoding="utf-8"))
        base = escenas["salon"]
        inst = {"electricidad": electricidad(cfg, base), "fontaneria": fontaneria(cfg, base)}
        plano(furgo, base, inst["electricidad"], "electricidad", version, OUT / "plano_electricidad.png")
        plano(furgo, base, inst["fontaneria"], "fontaneria", version, OUT / "plano_fontaneria.png")
        unifilar(cfg, inst["electricidad"], version, OUT / "esquema_unifilar.png")
        hidraulico(cfg, inst["fontaneria"], version, OUT / "esquema_fontaneria.png")
        with (OUT / "informe.md").open("a", encoding="utf-8") as fh:
            fh.write(informe_inst(inst))
        (OUT / "instalaciones.json").write_text(json.dumps(
            {k: {kk: vv for kk, vv in v.items() if kk != "posiciones"} for k, v in inst.items()},
            ensure_ascii=False, indent=2), encoding="utf-8")
    generar(furgo, version, escenas, analisis, OUT / "visor.html", inst)
    for e in ESTADOS:
        pe = analisis[e]["pesos"]
        print(f"{ESTADOS[e]}: {pe['masa_conversion']} kg, margen {pe['margen']} kg, "
              f"{len(analisis[e]['avisos'])} avisos")
    sitio = construir(RAIZ, OUT, version, analisis, opts.archivar, opts.nota)
    print(f"Listo: {OUT} y {sitio}")


if __name__ == "__main__":
    main()
