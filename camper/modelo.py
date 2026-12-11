"""Modelo por capas de la camperización: lee la configuración y arma la escena de cada estado."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

ESTADOS = {"salon": "Modo salón (cama recogida)", "cama": "Modo cama (extensión desplegada)"}


@dataclass
class Pieza:
    id: str
    nombre: str
    capa: str
    tipo: str  # solido | hueco | obstaculo | paso | zona
    caja: tuple  # (x0, y0, z0, dx, dy, dz) en mm
    masa: float = 0.0
    estado: str = "ambos"
    fuente: str = ""
    dentro_de: str | None = None
    nota: str = ""

    @property
    def lim(self):
        x0, y0, z0, dx, dy, dz = self.caja
        return (x0, x0 + dx), (y0, y0 + dy), (z0, z0 + dz)

    @property
    def centro(self):
        (a, b), (c, d), (e, f) = self.lim
        return ((a + b) / 2, (c + d) / 2, (e + f) / 2)

    @property
    def litros(self):
        _, _, _, dx, dy, dz = self.caja
        return dx * dy * dz / 1e6

    def activa(self, estado: str) -> bool:
        return self.estado in ("ambos", estado)


def cargar(config_dir: str | Path):
    config_dir = Path(config_dir)
    furgo = yaml.safe_load((config_dir / "furgo.yaml").read_text(encoding="utf-8"))
    dist = yaml.safe_load((config_dir / "distribucion.yaml").read_text(encoding="utf-8"))
    return furgo, dist


def _desde_furgo(furgo) -> list[Pieza]:
    piezas = []
    for o in furgo.get("obstaculos", []):
        piezas.append(Pieza(o["id"], o["nombre"], "carroceria", "obstaculo", tuple(o["caja"]), fuente="medido"))
    for z in furgo.get("zonas_paso", []):
        piezas.append(Pieza(z["id"], z["nombre"], "carroceria", "paso", tuple(z["caja"]), fuente="medido",
                            nota=z.get("nota", "")))
    ancho = furgo["caja"]["ancho_suelo"]
    for v in furgo.get("zonas_ventana", []):
        y0 = -10 if v["pared"] == "conductor" else ancho
        caja = (v["x"][0], y0, v["z"][0], v["x"][1] - v["x"][0], 10, v["z"][1] - v["z"][0])
        piezas.append(Pieza(v["id"], v["nombre"], "carroceria", "zona", caja, fuente="medido"))
    return piezas


def escena(furgo, dist, estado: str) -> list[Pieza]:
    """Todas las piezas visibles en un estado (salón o cama), incluidos obstáculos y zonas."""
    if estado not in ESTADOS:
        raise ValueError(f"Estado desconocido: {estado}")
    piezas = _desde_furgo(furgo)
    for p in dist.get("piezas", []):
        pieza = Pieza(
            id=p["id"], nombre=p["nombre"], capa=p["capa"], tipo=p["tipo"], caja=tuple(p["caja"]),
            masa=float(p.get("masa", 0)), estado=p.get("estado", "ambos"), fuente=p.get("fuente", ""),
            dentro_de=p.get("dentro_de"), nota=p.get("nota", ""),
        )
        if pieza.activa(estado):
            piezas.append(pieza)
    return piezas


def ancho_en(furgo, z: float) -> float:
    """Ancho interior chapa a chapa a la altura z (interpolación del perfil medido)."""
    perfil = sorted(furgo["caja"]["perfil"], key=lambda p: p["z"])
    if z <= perfil[0]["z"]:
        return perfil[0]["ancho"]
    for a, b in zip(perfil, perfil[1:]):
        if z <= b["z"]:
            t = (z - a["z"]) / (b["z"] - a["z"])
            return a["ancho"] + t * (b["ancho"] - a["ancho"])
    return perfil[-1]["ancho"]
