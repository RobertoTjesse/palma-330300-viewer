# La regla 3-30-300 en Palma de Mallorca

Visor interactivo en 3D de la regla 3-30-300 para Palma de Mallorca, calculado a partir del **LiDAR
PNOA 2024** (vuelo NPC03, ≥5 puntos/m²) del IGN/CNIG, catastro y OpenStreetMap.

> **En vivo:** https://robertotjesse.github.io/palma-330300-viewer/

## Qué se muestra

La regla 3-30-300 dice que toda vivienda debería:

| Regla | Criterio | Cómo se calcula aquí |
|---|---|---|
| **3** | ver al menos 3 árboles | vistas desde la copa de cada árbol: observador en la copa, objetivo a 1,8 m de altura, radio 30 m; se acumula +1 por cada píxel visible y se toma el **máximo sobre la huella del edificio** |
| **30** | un 30 % de cobertura de copa | fracción de píxeles con vegetación ≥2 m dentro de un radio de 500 m |
| **300** | un espacio verde a menos de 300 m | distancia por la red viaria OSM a un verde de ≥300 m² |

Cada edificio aparece coloreado según la regla activa: **verde** cumple, **naranja** no cumple,
**gris** sin datos (sin cobertura LiDAR o red viaria insuficiente).

Además:

- **Barrios**: al alejar el mapa, los edificios se funden y aparecen los barrios coloreados por su
  cuota de cumplimiento (rampa rojo → verde), sobre las **fronteras de los 5 distritos** (línea
  discontinua) y con la **clasificación oficial** de IBESTAT (89 barris en 5 distritos). Cada barrio
  lleva su distrito oficial y, cuando el nombre coincide, el nombre oficial del barri (código
  `07040_B…`). Geometría: **los 89 barris oficiales digitalizados** del mapa *Districtes i zones
  estadístiques* del IMI Palma (georreferenciado a UTM31N).
- **Buscador de direcciones**: geocodificador CartoCiudad del IGN, sin clave.
- **Fondo**: oscuro (OpenFreeMap, vectorial) u **ortofoto PNOA** del IGN por WMTS. Ninguno
  necesita clave de API.

## Resultados (Palma, 39 481 edificios con viviendas)

| Distrito | ≥3 árboles (viviendas) | ≥30 % copa | ≤300 m verde |
|---|---|---|---|
| Ponent | 77,1 % | 22,6 % | 68,1 % |
| Platja de Palma i Sant Jordi | 78,3 % | 5,9 % | 61,3 % |
| Nord | 71,2 % | 1,4 % | 54,5 % |
| Llevant | 66,2 % | 0,0 % | 48,1 % |
| Centre | 50,7 % | 0,0 % | 89,5 % |
| **Ciudad** | **71,0 %** | **7,9 %** | **60,2 %** |

Dos cifras conviven y conviene no confundirlas: en el mapa, cada edificio se colorea con el **máximo
de sus viviendas**, así que el 95,3 % de los edificios tiene al menos una vivienda que ve ≥3 árboles,
mientras que ponderando por vivienda el resultado baja al 71,0 %. Las columnas de la tabla son
**ponderadas por viviendas** (las que usa el visor).

Que en Centre y Llevant el 30 % de copa sea 0,0 % no es un error: el máximo de copa en 500 m medido
para cualquier vivienda es 18,3 % (Centre) y 20,2 % (Llevant), así que ninguna llega al umbral.

## Cómo está hecho

```
datos/buildings.geojsonl  →  tippecanoe  →  tile-join  →  pmtiles convert  →  data/palma.pmtiles
```

- **PMTiles** de 9,4 MB (teselas vectoriales z11–z16, capas `buildings` y `trees`). GitHub Pages sirve
  peticiones HTTP `Range`, así que el archivo se lee por trozos: el visor descarga solo las teselas
  que necesita.
- **MapLibre GL** dibuja los edificios en extrusión con su altura LiDAR real y las etiquetas del mapa
  base. Fondo vectorial **OpenFreeMap** (estilo `dark`): sin clave de API y sin límite de uso.
- Sin claves, sin servidor: todo es estático.

```
.
├── index.html            visor (MapLibre + PMTiles)
├── data/
│   ├── palma.pmtiles     edificios + árboles (9,4 MB)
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
- **Barrios digitalizados**: los **89 polígonos** de barrio se digitalizaron del mapa oficial *Districtes i zones estadístiques* del IMI Palma (PDF vectorial, georreferenciado por su retícula UTM: 7,76 m/pt). Verificado: **89/89** etiquetas dentro de su barri, **partición limpia (0 solapes)**, IoU ≥ 0,95 frente a los rellenos impresos; suma **208,4 km²** ≈ área municipal (208,6). Reproducción fiel a escala (no survey-grade). Nombres y distritos del IBESTAT (`CL_BARRIOS_ES53`).

## Fuentes y licencias

- LiDAR PNOA 2024 (NPC03) — © IGN/CNIG, uso libre con atribución.
- Catastro — © Dirección General del Catastro.
- OpenStreetMap — © colaboradores de OpenStreetMap, ODbL.
- OpenFreeMap (`tiles.openfreemap.org`, estilo `dark`) — © OpenStreetMap, datos ODbL.

Los datos derivados (PMTiles, agregados) se publican con la misma atribución. No se ha usado ninguna
capa 3D comercial (Google Photorealistic 3D Tiles): sus condiciones prohíben el almacenamiento y la
redistribución, y aquí todo se deriva del LiDAR del propio proyecto.
