# La regla 3-30-300 en Palma de Mallorca

Visor interactivo en 3D de la regla 3-30-300 para Palma de Mallorca, calculado a partir del **LiDAR
PNOA 2024** (vuelo NPC03, ≥5 puntos/m²) del IGN/CNIG, catastro y OpenStreetMap.

> **En vivo:** _se añade al publicar_

## Qué se muestra

La regla 3-30-300 dice que toda vivienda debería:

| Regla | Criterio | Cómo se calcula aquí |
|---|---|---|
| **3** | ver al menos 3 árboles | vistas desde la copa de cada árbol: observador en la copa, objetivo a 1,8 m de altura, radio 30 m; se acumula +1 por cada píxel visible y se toma el **máximo sobre la huella del edificio** |
| **30** | un 30 % de cobertura de copa | fracción de píxeles con vegetación ≥2 m dentro de un radio de 500 m |
| **300** | un espacio verde a menos de 300 m | distancia por la red viaria OSM a un verde de ≥300 m² |

Cada edificio aparece coloreado según la regla activa: **verde** cumple, **naranja** no cumple,
**gris** sin datos (sin cobertura LiDAR o red viaria insuficiente).

## Resultados (Palma, 39 481 edificios con viviendas)

| Distrito | ≥3 árboles (viviendas) | ≥30 % copa | ≤300 m verde |
|---|---|---|---|
| Ponent | 77,1 % | 22,6 % | 68,1 % |
| Platja de Palma i Sant Jordi | 78,3 % | 5,9 % | 61,3 % |
| Nord | 71,2 % | 1,4 % | 54,5 % |
| Llevant | 66,2 % | 0,0 % | 48,1 % |
| Centre | 50,7 % | 0,0 % | 89,5 % |
| **Ciudad** | **71,0 %** | **3,0 %** | **60,2 %** |

Que en Centre y Llevant el 30 % de copa sea 0,0 % no es un error: el máximo de copa en 500 m medido
para cualquier vivienda es 18,3 % (Centre) y 20,2 % (Llevant), así que ninguna llega al umbral.

## Cómo está hecho

```
datos/buildings.geojsonl  →  tippecanoe  →  tile-join  →  pmtiles convert  →  data/palma.pmtiles
```

- **PMTiles** de 9,4 MB (teselas vectoriales z11–z16, capas `buildings` y `trees`). GitHub Pages sirve
  peticiones HTTP `Range`, así que el archivo se lee por trozos: el visor descarga solo las teselas
  que necesita.
- **MapLibre GL** dibuja los edificios en extrusión con su altura LiDAR; **deck.gl** añade la
  agregación hexagonal en 3D.
- Sin claves de API y sin servidor: todo es estático.

```
.
├── index.html            visor (MapLibre + PMTiles + deck.gl)
├── data/
│   ├── palma.pmtiles     edificios + árboles (9,4 MB)
│   ├── centroids.json    centroides para los hexágonos (1,2 MB)
│   ├── districts.json    polígonos y tabla por distrito
│   └── meta.json         totales de la ciudad
└── scripts/
    └── serve_range.py    servidor local con soporte Range (pmtiles no funciona sin él)
```

## Desarrollo local

`python -m http.server` **no sirve**: responde 200 con todo el cuerpo y PMTiles necesita 206. Usa el
servidor incluido:

```bash
python3 scripts/serve_range.py 8899     # → http://127.0.0.1:8899
```

## Limitaciones

- **Sin término de terreno** en el cálculo de visibilidad: el ráster de obstáculos es altura sobre el
  suelo, así que las colinas de Palma no bloquean la vista (sí los edificios y las copas).
- **Palmeras infrarrepresentadas**: el ITD detecta mal las copas de palmera; no se ha añadido un paso
  específico.
- **Se incluyen árboles forestales** (Serra de Tramuntana). Su efecto sobre el resultado es ≤0,34
  puntos porcentuales.
- **Cinco distritos, no barrios**: no hay capa oficial de barrios accesible; OSM solo cubre el 17,6 %.

## Fuentes y licencias

- LiDAR PNOA 2024 (NPC03) — © IGN/CNIG, uso libre con atribución.
- Catastro — © Dirección General del Catastro.
- OpenStreetMap — © colaboradores de OpenStreetMap, ODbL.
- Carto basemaps (teselas de fondo) — © CARTO, © OpenStreetMap.

Los datos derivados (PMTiles, agregados) se publican con la misma atribución. No se ha usado ninguna
capa 3D comercial (Google Photorealistic 3D Tiles): sus condiciones prohíben el almacenamiento y la
redistribución, y aquí todo se deriva del LiDAR del propio proyecto.
