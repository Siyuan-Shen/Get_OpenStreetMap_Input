# Get_OpenStreetMap_Input

This package processes **OpenStreetMap (OSM) road shapefiles** into gridded road density and nearest-road-distance rasters over North America, to be used as input features for the PM2.5 species deep learning model (`PM25_Speices_DL_2023`).

---

## Overview

The pipeline converts per-region OSM road shapefiles into a series of 0.01° × 0.01° raster maps covering North America (lat: 10°–70°N, lon: 180°–40°W). It produces two types of spatial features per road class:

- **Road density** — total road length (km) within each grid cell
- **Nearest road distance** — great-circle distance (km) from each grid cell to the nearest cell that contains roads

These are computed for individual road types (`motorway`, `primary`, `secondary`, `trunk`, `unclassified`, `residential`) and also for two aggregate categories (`major_roads`, `minor_roads`). Final model inputs use log-transformed versions of all maps.

---

## Pipeline Steps

The pipeline must be run in the following order:

### Step 1 — Per-region road density rasters

**Script:** `main.py`

Reads OSM road shapefiles for each US state or Canadian province, filters by road type, and rasterizes road geometries onto a 0.01° grid by computing road length (km) per cell. Outputs one NetCDF file per region × road type combination.

**Input:**
```
/my-projects/OpenStreetMap/shapefiles/{YEAR}/{Country}/{region}-latest-free/gis_osm_roads_free_1.shp
```

**Output:**
```
/my-projects/OpenStreetMap/raster_ncfiles/{YEAR}/{entry}/OpenStreetMap-{entry}-RoadDensityMap_{region}_{YEAR}.nc
```

**Usage:**

To process specific regions for a single country:
```bash
python3 main.py \
  --Country 'USA' \
  --regions_list 'california' 'texas' \
  --Entry_List_forRegional_RoadDensityMap 'residential'
```

To process all US states + Canadian provinces and assemble the full North America map (controlled by the `derive_NA_RoadDensityMap_switch` flag inside `main.py`), simply run:
```bash
python3 main.py
```

The `derive_NA_RoadDensityMap_switch` flag (default `True`) triggers **Step 2** automatically after per-region processing.

---

### Step 2 — North America-wide road density map (assembled from regions)

**Function:** `derive_raster_RoadDensityMap_forNA` (called from `main.py`)

Assembles all regional NetCDF rasters onto a single North America grid (6000 × 13000 cells). The assembled map is saved as `.npy` and replicated for each output year (1998–2023), since OSM data represents a snapshot that is applied uniformly across years.

**Output:**
```
/my-projects/Projects/PM25_Speices_DL_2023/data/input_variables_map/OpenStreetMap_RoadDensity_input/{YEAR}/OpenStreetMap-NorthAmerica-{entry}-RoadDensityMap_{YEAR}.npy
```

---

### Step 3 — Nearest road pixel distance

**Script:** `main_nearest_roaddensity_pixels.py`

For a given road type, identifies all grid cells with nonzero road density, then uses nearest-neighbor interpolation to find the closest such cell for every pixel in the NA domain. Computes the great-circle distance to that nearest road pixel.

**Input:** North America road density `.npy` from Step 2 (reads from year `2020` as the reference)

**Output:**
```
/my-projects/Projects/PM25_Speices_DL_2023/data/input_variables_map/OpenStreetMap_RoadDensity_NearestDistances_forEachPixels_input/{entry}_NearestDistances/OpenStreetMap-{entry}_NearestDistances-NearestDistanceforEachPixel_001x001_NA_{YEAR}.npy
```

**Usage:**
```bash
python3 main_nearest_roaddensity_pixels.py -R 'residential'
```

Run separately for each road type: `motorway`, `primary`, `secondary`, `trunk`, `unclassified`, `residential`.

> **Note:** This step is memory- and time-intensive. It requires ~200 GB RAM and is intended to run on a HPC cluster (see [Cluster Execution](#cluster-execution)).

---

### Step 4 — Aggregated road variables

**Script:** `aggreagte_road_variables.py`

Aggregates individual road type maps into two composite categories:

| Category | Road types included |
|---|---|
| `major_roads` | `motorway`, `trunk`, `primary`, `secondary` |
| `minor_roads` | `unclassified`, `residential` |

- **Density**: summed across road types
- **Nearest distance**: minimum across road types (i.e., nearest to any road in the category)

Outputs are saved for all years 1998–2023.

**Usage:**
```bash
python3 aggreagte_road_variables.py
```

> Steps 1–3 must be completed for all constituent road types before running this step.

---

### Step 5 — Log-transformed road maps

**Script:** `main_log_road_map.py`

Applies a `log(x + 1)` transformation to all road density and nearest-distance maps (for year 2023) and saves the results as model-ready `.npy` files.

**Output:**
```
/my-projects/Projects/PM25_Speices_DL_2023/data/input_variables_map/OpenStreetMap_log_road_map_data/OpenStreetMap-{tagname}-LogRoadMap_001x001.npy
```

**Usage:**
```bash
python3 main_log_road_map.py
```

---

## Directory Structure

```
Get_OpenStreetMap_Input/
├── main.py                              # Step 1 + 2: regional rasters → NA map
├── main_nearest_roaddensity_pixels.py   # Step 3: nearest road distance
├── aggreagte_road_variables.py          # Step 4: aggregate major/minor roads
├── main_log_road_map.py                 # Step 5: log-transform all maps
├── run_std_pre.bsub                     # LSF job submission script
├── OSM_pkg/
│   ├── __init__.py
│   ├── Assemble_Func.py    # High-level pipeline functions
│   ├── iostream.py         # File I/O (load/save .npy, .nc, .shp)
│   ├── data_func.py        # Nearest-pixel distance computation
│   ├── gpdDate2Raster_func.py  # Vector-to-raster conversion
│   └── utils.py            # Shared path constants
```

---

## Data Requirements

### Input OSM shapefiles

Download regional OSM shapefiles from [Geofabrik](https://download.geofabrik.de/). Each region should be extracted to:

```
/my-projects/OpenStreetMap/shapefiles/{YEAR}/{Country}/{region}-latest-free/gis_osm_roads_free_1.shp
```

Supported regions:

- **USA**: All 50 states (California split into `norcal` / `socal`)
- **Canada**: All 13 provinces and territories

### Auxiliary geographic grids

The following pre-computed lat/lon grid arrays must exist:

```
/my-projects/Projects/PM25_Speices_DL_2023/data/input_variables_map/tSATLAT_NA.npy      # 1D lat array
/my-projects/Projects/PM25_Speices_DL_2023/data/input_variables_map/tSATLON_NA.npy      # 1D lon array
/my-projects/Projects/PM25_Speices_DL_2023/data/input_variables_map/tSATLAT_NA_MAP.npy  # 2D lat grid
/my-projects/Projects/PM25_Speices_DL_2023/data/input_variables_map/tSATLON_NA_MAP.npy  # 2D lon grid
```

---

## Dependencies

| Package | Purpose |
|---|---|
| `numpy` | Array operations |
| `geopandas` | Reading OSM shapefiles |
| `netCDF4` | Reading/writing regional NC files |
| `rasterio` | Affine transforms for rasterization |
| `shapely` | Grid cell geometry (bounding boxes) |
| `scipy` | Nearest-neighbor interpolation |
| `affine` | Coordinate transform construction |

Install dependencies:
```bash
pip install numpy geopandas netCDF4 rasterio shapely scipy affine
```

---

## Cluster Execution

The pipeline is designed to run on a **LSF HPC cluster** using the provided job script:

```bash
bsub < run_std_pre.bsub
```

Key resource requirements in `run_std_pre.bsub`:

```bash
#BSUB -n 2              # 2 CPU cores
#BSUB -W 499:00         # Up to ~499 hours walltime
#BSUB -R "rusage[mem=200GB] span[hosts=1]"
#BSUB -a 'docker(syword/python3-pytorch:2024.09)'
```

Edit the script to uncomment the desired step before submitting.

---

## Output Summary

| File pattern | Description |
|---|---|
| `raster_ncfiles/{YEAR}/{entry}/OpenStreetMap-{entry}-RoadDensityMap_{region}_{YEAR}.nc` | Per-region road density NetCDF |
| `OpenStreetMap_RoadDensity_input/{YEAR}/OpenStreetMap-NorthAmerica-{entry}-RoadDensityMap_{YEAR}.npy` | NA-wide road density |
| `OpenStreetMap_RoadDensity_NearestDistances_forEachPixels_input/{entry}_NearestDistances/..._{YEAR}.npy` | Nearest road distance |
| `OpenStreetMap_log_road_map_data/OpenStreetMap-{tagname}-LogRoadMap_001x001.npy` | Log-transformed maps (model input) |

Road type tags: `motorway`, `primary`, `secondary`, `trunk`, `unclassified`, `residential`, `major_roads`, `minor_roads`
