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
| `camper/visor.py` + `visor_plantilla.html` | — | Visor 3D en un solo HTML, sin librerías externas |

## Uso

```bash
pip install pyyaml matplotlib
python build.py
```

Salida en `out/`: `planos_salon.png`, `planos_cama.png`, `informe.md`, `analisis.json` y `visor.html` (se abre con doble clic).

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

- Capa 3: corredores de cable y tubo (polilíneas por paredes, suelo y techo) y su longitud.
- Capa 5: esquema unifilar y cálculo de secciones de cable a partir de las cargas.
- Simulación del balance energético con datos solares de PVGIS.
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
