# Mumbai development map

The [PNG](mumbai-development-map.png) and [SVG](mumbai-development-map.svg) show the 24 Brihanmumbai Municipal Corporation (BMC) administrative wards across Greater Mumbai. The Bandra West inset shows the game-frame footprint recorded in the [Ranwar / Hill Road greybox](../evidence/hill-road/greybox-map/GREYBOX_MAP.md). It is the sole `v1` preview. Every ward is `TBD` and locked, including the portion of H/West outside that footprint.

## Status and promotion

| Registry status | Map meaning |
|---|---|
| `TBD` with `locked: true` | Grey hatching and `LOCKED`. The area awaits selection and a brief. |
| `in-progress` | Amber. A selected area is going through the area-recreation stages. |
| `v1` | Coral. A first preview exists and has a recorded review. Game integration follows the signed greybox and engine acceptance gates. |

[areas.json](areas.json) holds the status for each ward or area. Within a ward, a smaller project footprint takes precedence over the ward's default status. `lonlat_polygon` uses GeoJSON `Polygon` or `MultiPolygon` geometry in `[longitude, latitude]` order. `game_frame_bounds_xz` is `[xmin, zmin, xmax, zmax]` in metres. For wards it is the source polygon's projected bounding box. Ranwar's envelope comes from `greybox-map/scene.json`, with each corner transformed to geographic coordinates using the [shared game frame](../AREA_RECREATION.md#shared-ground-rules-all-stages). The map is a development index, and game boundary and access are governed by the area evidence and runtime gates.

1. When an area is selected, add its project footprint inside the appropriate ward, set `status` to `in-progress`, set `locked` to `false` and record the evidence path and date. Keep the surrounding ward locked. Follow [stage 0](../AREA_RECREATION.md#stage-0-brief-and-scaffold) for bounds and reference anchors.
2. Once the preview has been reviewed, set that entry to `v1`, record the exact verdict from the area review and update the date. Link the evidence folder and rebuild the map. Ranwar's recorded verdict is `PASS WITH DEFECTS`.
3. Sign the [greybox lock](../GREYBOX_LOCK.md) and complete the engine acceptance evidence before replacing any in-game area. The registry's `locked` field represents planning access at the footprint level. The greybox lock owns art and game-integration approval.

## Rebuild locally

From `docs/workflows/city-map/`, render both formats from the saved inputs. Rendering makes no network requests.

```powershell
uv run --no-project --with matplotlib --with shapely python -X utf8 render_city_map.py
```

The renderer loads the registry, the `districts`, `coast` and `roads` snapshots in `osm/`, and `osm/context.geojson`. `zones.json`, the empty legacy OSM `wards.json` and a separate 903-way Overpass rail snapshot are retained as source receipts. The ward polygons in the registry come from the BMC dataset below.

To refresh the context source, download the regional PBF and extract the rail, water, park and place layers. The saved extract uses OSM base 21 November 2026 and contains 1,130 rail ways, 155 water features, eight parks and 164 place points, with no geometry decoding skips. Rail covers mainline, branch, metro, light rail and monorail. Water covers lakes and reservoirs. Parks cover national parks and protected areas. Places are retained as reference points for future area selection.

```powershell
curl.exe -fSL 'https://download.bbbike.org/osm/bbbike/Bombay/Bombay.osm.pbf' -o 'osm/Bombay.osm.pbf'
uv run --no-project --with osmium --with shapely python -X utf8 prepare_city_map.py --pbf osm/Bombay.osm.pbf
```

Use `python -X utf8 fetch_city.py districts coast roads` only when refreshing the Overpass snapshots. Preserve the previous snapshot if Overpass is unavailable. The following command can seed a missing registry from `bmc-wards.geojson` and the Ranwar scene bounds. It refuses to overwrite an existing registry, where project statuses are maintained.

```powershell
uv run --no-project --with shapely python -X utf8 prepare_city_map.py --init-registry
```

Open the output PNG and check the whole-city ward labels, the H/West boundary and the inset at full size. After a status update, also check that the new footprint has the intended colour, label and extent.

To regenerate the offline Unreal map, run this from the game repository root. The generator uses the same ward snapshot, area registry and Ranwar greybox street lines.

```powershell
uv run --no-project --with 'shapely>=2.1' python -B -X utf8 unreal/Tools/generate_mumbai_map_data.py
```

The generated C++ data supplies the fullscreen ward map and the playable bounds and mapped street lines in the Ranwar HUD. The active driving route, Nagrana footway and current objective come from the game.

## Sources and rights

- Districts, coast, roads, rail, water, parks and places are © OpenStreetMap contributors under ODbL 1.0. Districts, coast and roads were retrieved through Overpass on 28 November 2026. Their exact queries and base times are in [osm/FETCHED.json](osm/FETCHED.json). Context geometry comes from the [BBBike Mumbai extract](https://download.bbbike.org/osm/bbbike/Bombay/). Retain the attribution and consult the ODbL share-alike requirements when redistributing an adapted OSM database or its outputs. [OpenStreetMap attribution and licence](https://www.openstreetmap.org/copyright)
- Ward polygons come from the MCGM/BMC [Mumbai Wards Map](https://data.opencity.in/dataset/mumbai-wards-map), published by OpenCity as public domain. The saved `bmc-wards.geojson` is the Bharatlas conversion under CC0 1.0, with source snapshot 26 May 2026. The ward codes match the BMC Environment Status Report 2024–25. [Bharatlas ward dataset](https://bharatlas.com/view/wards_mumbai) · [BMC Environment Status Report](https://r3app.mcgm.gov.in/irj/go/km/docs/documents/MCGM%20Department%20List/Environment/Docs/Environment%20Status%20Report%20%202024-25%20%28English%29.pdf)
- Ranwar / Hill Road's footprint comes from the locally authored [greybox evidence](../evidence/hill-road/greybox-map/GREYBOX_MAP.md). The map uses open geographic sources and this project envelope.
