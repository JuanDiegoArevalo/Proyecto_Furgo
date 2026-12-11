# Proyecto_Furgo
Repositorio con toda la información y avances de la transformación de una furgoneta VW Crafter.

Simulaciones publicadas: https://juandiegoarevalo.github.io/Proyecto_Furgo/


Todo sale de dos ficheros de configuración. Cambias una medida, ejecutas `build.py` y se regeneran los planos, el informe y el visor 3D.

## Estructura (por capas)

| Fichero | Capa | Qué contiene |
| --- | --- | --- |
| `config/furgo.yaml` | 0 · Envolvente | Caja medida, perfil de las paredes, pasos de rueda, ejes, masas de la ficha, zonas de paso y de ventana |
| `config/distribucion.yaml` | 1–2 · Distribución en bloques | Muebles, depósitos, batería, calefacción, ventanas… con su caja, masa y estado (salón/cama) |
| `camper/modelo.py` | — | Lee la configuración y arma la escena de cada estado |
| `camper/analisis.py` | — | Choques, piezas que no caben, pesos por eje, margen de carga útil, litros libres, medidas clave |
| `camper/planos.py` | — | Planta, alzado y sección a escala (PNG) |
| `config/instalaciones.yaml` | 3 y 5 · Instalaciones | Puntos de luz, enchufes, grifos y ducha; corredores por donde van cables y tubos; circuitos con su potencia; tuberías |
| `camper/instalaciones.py` | — | Recorridos por el camino más corto, longitudes, secciones de cable, fusibles y balance energético |
| `camper/planos_inst.py` | — | Plano solo eléctrico, plano solo de fontanería, esquema unifilar y esquema hidráulico |
| `camper/visor.py` + `visor_plantilla.html` | — | Visor 3D en un solo HTML, sin librerías externas |

## Uso

```bash
pip install pyyaml matplotlib
python build.py
```

Salida en `out/`: `planos_salon.png`, `planos_cama.png`, `plano_electricidad.png`, `esquema_unifilar.png`, `plano_fontaneria.png`, `esquema_fontaneria.png`, `informe.md`, `analisis.json`, `instalaciones.json` y `visor.html` (se abre con doble clic).

## Instalaciones

- Para mover un enchufe, una luz o la ducha, cambia su `en: [x, y, z]` en `config/instalaciones.yaml`.
- Los cables y tubos siguen los `corredores` (paredes, techo, zócalos). Si añades un corredor, los recorridos se recalculan solos por el camino más corto.
- La sección de cada cable sale de la caída de tensión (ida y vuelta, cobre) y de una tabla orientativa de intensidad admisible; el fusible es 1,25 veces la corriente. Son cifras para comparar distribuciones: contrástalas con los manuales de cada equipo.

## Sistema de coordenadas

Origen en la esquina entre la mampara, la pared del conductor y el suelo de chapa. X hacia las puertas traseras, Y hacia la pared del copiloto, Z hacia arriba. Todo en mm. Cada pieza es `caja: [x0, y0, z0, largo_x, ancho_y, alto_z]`.

## Cómo añadir una pieza

Añade una línea en `config/distribucion.yaml`:

```yaml
- {id: termo, nombre: Termo 10 l, capa: agua, tipo: solido, fuente: propuesta,
   caja: [100, 400, 0, 350, 350, 300], masa: 14, estado: ambos, dentro_de: cocina_lateral}
```

`tipo: solido` se comprueba contra choques; `tipo: hueco` es un mueble que puede contener piezas (`dentro_de`).

## Próximas capas

- Simulación del balance energético mes a mes con datos solares de PVGIS.
- Exportación a glTF/STEP para render en Blender o planos en FreeCAD.

## Web de simulaciones (GitHub Pages)

`build.py` también monta la carpeta `sitio/`: una portada con la versión actual (maqueta 3D, planos, informe) y el historial de versiones.

Puesta en marcha, una sola vez:

1. Crea un repositorio en GitHub y sube esta carpeta.
2. En el repositorio: **Settings → Pages → Source: GitHub Actions**.
3. Haz un push a `main`. El flujo `.github/workflows/maqueta.yml` instala las dependencias, ejecuta `build.py` y publica `sitio/` en `https://<usuario>.github.io/<repositorio>/`.

Trabajo diario:

- Cambias `config/*.yaml` (o el código) y haces push: la web se regenera sola en 1–2 minutos.
- Para guardar un hito en el historial: `python build.py --archivar --nota "qué cambió"`, sube el número de `version` en `config/distribucion.yaml` antes, y haz commit de `sitio/versiones/`.
- Para verlo en local antes de subir: `python build.py` y abre `sitio/index.html`.
