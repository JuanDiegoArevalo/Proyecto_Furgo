"""Monta la web estática (carpeta sitio/): versión actual + historial de versiones archivadas."""
from __future__ import annotations

import json
import shutil
from datetime import date
from html import escape
from pathlib import Path

ARCHIVOS = ["visor.html", "planos_salon.png", "planos_cama.png", "plano_electricidad.png", "esquema_unifilar.png",
            "plano_fontaneria.png", "esquema_fontaneria.png", "informe.md", "analisis.json"]


def _copiar(out: Path, destino: Path, info: dict):
    destino.mkdir(parents=True, exist_ok=True)
    for nombre in ARCHIVOS:
        origen = out / nombre
        if origen.exists():
            shutil.copy2(origen, destino / ("index.html" if nombre == "visor.html" else nombre))
    (destino / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")


def _resumen(version: str, analisis: dict, nota: str) -> dict:
    s, c = analisis["salon"]["pesos"], analisis["cama"]
    return {
        "version": version,
        "fecha": date.today().isoformat(),
        "masa": s["masa_conversion"],
        "margen": s["margen"],
        "eje_trasero": s["carga_eje_trasero"],
        "avisos": len(analisis["salon"]["avisos"]) + len(c["avisos"]),
        "nota": nota,
    }


def _fila(info: dict, enlace: str) -> str:
    fecha = "/".join(reversed(info["fecha"].split("-")))
    return (f"<tr><td><a href='{escape(enlace)}'>v{escape(info['version'])}</a></td><td>{escape(fecha)}</td>"
            f"<td class='n'>{info['masa']} kg</td><td class='n'>{info['margen']} kg</td>"
            f"<td class='n'>+{info['eje_trasero']} kg</td><td class='n'>{info['avisos']}</td>"
            f"<td>{escape(info.get('nota', ''))}</td></tr>")


def construir(raiz: Path, out: Path, version: str, analisis: dict, archivar: bool, nota: str = ""):
    sitio = raiz / "sitio"
    info = _resumen(version, analisis, nota)
    _copiar(out, sitio / "actual", info)
    if archivar:
        _copiar(out, sitio / "versiones" / f"v{version}", info)

    versiones = []
    for f in (sitio / "versiones").glob("*/info.json"):
        versiones.append((json.loads(f.read_text(encoding="utf-8")), f"versiones/{f.parent.name}/"))
    versiones.sort(key=lambda v: (v[0]["fecha"], v[0]["version"]), reverse=True)
    filas = "".join(_fila(i, e) for i, e in versiones) or \
        "<tr><td colspan='7'>Aún no hay versiones archivadas. Usa <code>python build.py --archivar</code>.</td></tr>"

    figuras = [("plano_electricidad.png", "Plano eléctrico"), ("esquema_unifilar.png", "Esquema unifilar"),
               ("plano_fontaneria.png", "Plano de fontanería"), ("esquema_fontaneria.png", "Esquema de fontanería")]
    extra = "".join(f'<a class="card" href="actual/{a}"><img src="actual/{a}" alt="{t}"><p>{t}</p></a>'
                    for a, t in figuras if (out / a).exists())
    html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Crafter camper · simulaciones</title>
<link href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@800&family=Red+Hat+Text:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:dark;--bg:#0b1433;--panel:#121d45;--line:#26346b;--ink:#eef1fb;--quiet:#a9b3d6;--acc:#f7e463}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Red Hat Text",system-ui,sans-serif}}
main{{max-width:1100px;margin:0 auto;padding:32px 16px 56px}}
h1{{font:800 clamp(32px,5vw,48px)/1.05 "Red Hat Display",system-ui,sans-serif;margin:0 0 8px}}
h2{{font:800 24px/1.1 "Red Hat Display",system-ui,sans-serif;margin:40px 0 12px}}
p{{color:var(--quiet);max-width:70ch}}
a{{color:var(--acc)}}
.hero{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:16px;margin-top:20px}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px}}
.card img{{width:100%;border-radius:8px;background:#fff}}
.dos{{grid-template-columns:repeat(auto-fit,minmax(min(100%,440px),1fr))}}
.card p{{margin:8px 0 0;color:var(--ink)}}
.btn{{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:8px;background:var(--acc);color:#0b1433;font-weight:600;text-decoration:none}}
.figs{{display:flex;flex-wrap:wrap;gap:24px;margin:16px 0}}
.figs b{{display:block;font:800 28px/1 "Red Hat Display",sans-serif}}
.figs span{{font-size:13px;color:var(--quiet)}}
.scroll{{overflow-x:auto}}
table{{width:100%;border-collapse:collapse;font-size:14px}}
th,td{{text-align:left;padding:8px 6px;border-bottom:1px solid var(--line)}}
th{{color:var(--quiet);font-weight:500}}
td.n{{text-align:right;white-space:nowrap}}
</style></head><body><main>
<h1>Crafter camper · simulaciones</h1>
<p>Cada vez que se actualiza la configuración del modelo, esta página se regenera con la maqueta 3D, los planos a escala, los planos de electricidad y fontanería y el cálculo de pesos.</p>
<div class="hero">
  <div class="card">
    <h2 style="margin-top:0">Versión actual · v{escape(version)}</h2>
    <div class="figs">
      <div><b>{info['margen']} kg</b><span>margen de carga útil</span></div>
      <div><b>{info['masa']} kg</b><span>masa de la conversión</span></div>
      <div><b>{info['avisos']}</b><span>avisos</span></div>
    </div>
    <a class="btn" href="actual/">Abrir la maqueta 3D</a>
    <p><a href="actual/informe.md">Informe</a> · <a href="actual/analisis.json">Datos del análisis</a></p>
  </div>
  <a class="card" href="actual/planos_salon.png"><img src="actual/planos_salon.png" alt="Planos a escala en modo salón"></a>
  <a class="card" href="actual/planos_cama.png"><img src="actual/planos_cama.png" alt="Planos a escala en modo cama"></a>
</div>
<h2>Instalaciones</h2>
<div class="hero dos">{extra}</div>
<h2>Historial de versiones</h2>
<div class="scroll"><table><thead><tr><th>Versión</th><th>Fecha</th><th>Masa</th><th>Margen</th><th>Eje trasero</th><th>Avisos</th><th>Cambio</th></tr></thead>
<tbody>{filas}</tbody></table></div>
</main></body></html>"""
    (sitio / "index.html").write_text(html, encoding="utf-8")
    return sitio
