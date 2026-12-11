# Informe de la distribución v0.2

## Modo salón (cama recogida)

- Masa de la conversión: 584 kg (+72 kg eje delantero, +512 kg eje trasero)
- Carga útil disponible: 1314 kg; pasajeros extra y equipaje: 250 kg; **margen: 480 kg**
- Centro de gravedad de la conversión (X, Y, Z): [1717, 840, 691] mm; desvío lateral -40 mm (negativo = hacia el conductor)

| Medida | Valor |
| --- | --- |
| Pasillo entre sofás | 700 mm |
| Cama | 950 × 1700 mm |
| Altura libre sentado en la cama | 930 mm |
| Frente de cocina (pared conductor) | 1210 mm |
| Distancia batería–inversor (centros) | 0.54 m |
| Depósito a puertas traseras (ducha) | 0.66 m |

| Mueble | Litros brutos | Litros libres |
| --- | --- | --- |
| Garaje bajo la cama fija | 1405 | 1091 |
| Sofá izquierdo (cajón) | 117 | 84 |
| Sofá derecho (cajón) | 117 | 57 |
| Mueble cocina (pared conductor) | 632 | 473 |
| Mueble cocina (mampara) | 239 | 239 |
| Armario alto (pared conductor) | 116 | 116 |

Avisos:

- Ninguno

## Modo cama (extensión desplegada)

- Masa de la conversión: 584 kg (+78 kg eje delantero, +506 kg eje trasero)
- Carga útil disponible: 1314 kg; pasajeros extra y equipaje: 250 kg; **margen: 480 kg**
- Centro de gravedad de la conversión (X, Y, Z): [1680, 830, 698] mm; desvío lateral -50 mm (negativo = hacia el conductor)

| Medida | Valor |
| --- | --- |
| Pasillo entre sofás | 700 mm |
| Cama | 1900 × 1700 mm |
| Altura libre sentado en la cama | 930 mm |
| Frente de cocina (pared conductor) | 1210 mm |
| Distancia batería–inversor (centros) | 0.54 m |
| Depósito a puertas traseras (ducha) | 0.66 m |

| Mueble | Litros brutos | Litros libres |
| --- | --- | --- |
| Garaje bajo la cama fija | 1405 | 1214 |
| Sofá izquierdo (cajón) | 117 | 84 |
| Sofá derecho (cajón) | 117 | 57 |
| Mueble cocina (pared conductor) | 632 | 473 |
| Mueble cocina (mampara) | 239 | 239 |
| Armario alto (pared conductor) | 116 | 116 |

Avisos:

- Paso de la puerta corredera y Extensión de la cama (desplegada): invade una zona de paso (0.7 l de solape)
- Paso de la puerta corredera y Colchón parte extensión: invade una zona de paso (2.9 l de solape)

## Instalación eléctrica

| Id | Cable | Largo (m) | Corriente (A) | Sección (mm²) | Fusible (A) | Caída (%) |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | Batería → cuadro | 1.73 | 100 | 35 | 125 | 1.4 |
| P2 | Batería → inversor-cargador | 1.41 | 272 | 120 | 350 | 0.9 |
| P3 | Batería arranque → DC-DC | 5.56 | 50 | 50 | 70 | 1.6 |
| P4 | Placas → MPPT | 4.66 | 11 | 4 | 15 | 0.6 |
| P5 | Toma exterior → inversor | 1.97 | 16 | 2.5 | 20 | 0.2 |
| C1 | Luces de techo | 9.6 | 1.0 | 1.5 | 2 | 1.9 |
| C2 | LED indirectas sofás | 4.39 | 1.0 | 1.5 | 2 | 0.9 |
| C3 | Nevera de compresor | 4.42 | 5.0 | 2.5 | 7.5 | 2.6 |
| C4 | Bomba de agua | 1.67 | 5.0 | 1.5 | 7.5 | 1.6 |
| C5 | Calefacción diésel | 3.5 | 8.3 | 4 | 15 | 2.1 |
| C6 | USB y 12 V cocina | 5.36 | 3.3 | 2.5 | 5 | 2.1 |
| C7 | USB cama | 7.59 | 3.3 | 2.5 | 5 | 3.0 |
| C8 | Panel de control y monitor | 2.85 | 0.2 | 1.5 | 1 | 0.1 |
| A1 | Horno multifunción | 5.55 | 7.8 | 1.5 | 10 | 0.4 |
| A2 | Enchufe cocina | 3.81 | 4.3 | 1.5 | 7.5 | 0.2 |
| A3 | Enchufes salón y cama | 5.56 | 1.3 | 1.5 | 2 | 0.1 |

- Consumo estimado: 1895 Wh/día; batería útil 3456 Wh (1.8 días sin cargar)
- Solar: 3900 Wh/día en verano y 1500 en invierno; alternador 675 Wh por hora de conducción
- Balance diario: verano +2005 Wh; invierno -395 Wh; invierno conduciendo 1 h +280 Wh

## Fontanería

| Id | Tramo | Tipo | Ø (mm) | Largo (m) | Previsto |
| --- | --- | --- | --- | --- | --- |
| T1 | Llenado | llenado | 38 | 1.36 |  |
| T2 | Venteo | venteo | 16 | 1.59 |  |
| T3 | Vaciado agua limpia | llenado | 16 | 0.15 |  |
| T4 | Depósito → filtro | fria | 12 | 2.0 |  |
| T5 | Filtro → bomba | fria | 12 | 0.19 |  |
| T6 | Bomba → vaso de expansión | fria | 12 | 0.24 |  |
| T7 | Fría → grifo del fregadero | fria | 12 | 4.04 |  |
| T8 | Fría → ducha trasera | fria | 12 | 3.85 |  |
| T9 | Fría → termo (previsto) | fria | 12 | 4.55 | sí |
| T10 | Caliente → grifo (previsto) | caliente | 12 | 2.45 | sí |
| T11 | Caliente → ducha (previsto) | caliente | 12 | 6.0 | sí |
| T12 | Desagüe del fregadero | gris | 32 | 0.76 |  |
| T13 | Vaciado de grises | gris | 32 | 0.17 |  |
