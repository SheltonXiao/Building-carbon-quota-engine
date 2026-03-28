# Architecture

## System Overview

The engine is built around a **three-layer architecture**:

```
┌─────────────────────────────────────────────────────────────────┐
│  MAIN LAYER (scripts/)                                           │
│  • Input parsing & data loading      (dataLoader.py)            │
│  • Building/function initialization  (dataInitialization.py)    │
│  • Energy quota calculation          (energyCalculation.py)     │
│  • Energy baseline adjustment        (energyModification.py)    │
│  • Usage intensity modification      (intensityModification.py) │
│  • Database read/write               (dataReadFromDB.py)        │
├─────────────────────────────────────────────────────────────────┤
│  UTILITY LAYER (utils/)                                          │
│  • OOP data model: Building, function, Calculation (building.py,│
│    function.py, dataStructure.py, calculation.py)               │
│  • Climate zone mapping              (placeInZone.py)           │
│  • Standard look-up & cross-indexing (standard.py)              │
│  • Unit conversion (kWh/kgce/GJ/Nm³) (unitConversion.py)       │
│  • Data cleaning                     (valueReplacement.py)      │
├─────────────────────────────────────────────────────────────────┤
│  DATA LAYER (data/, input/)                                      │
│  • Energy standard tables            (data/*.xlsx)              │
│  • Climate zone table                (data/CityandClimate.xlsx) │
│  • Energy sub-split ratios           (data/energyRatio.xlsx)    │
│  • Unit conversion tables            (data/unitConversion.xlsx) │
│  • Sample building input & factors   (input/*.json)             │
└─────────────────────────────────────────────────────────────────┘
```

---

## Repository Layout

```
.
├── data/                       # Standard threshold tables (Excel files)
│   ├── standard.xlsx           # Index: which standard to use per province/city/type
│   ├── data.xlsx               # Actual energy limit values, multi-sheet
│   ├── CityandClimate.xlsx     # City → climate zone lookup (731 cities)
│   ├── energyRatio.xlsx        # Heating/cooling/other split ratios
│   ├── elecGasRatio.xlsx       # Electricity & gas proportion data
│   ├── heatingstandard.xlsx    # Heating standard index
│   ├── heatingdata.xlsx        # Heating standard values
│   ├── garbagestandard.xlsx    # Underground garage standard index
│   ├── garbagedata.xlsx        # Garage energy limit values
│   └── unitConversion.xlsx     # Conversion factors (GB/T 2589-2020)
│
├── input/                      # Sample JSON inputs for local testing
│   ├── calculation.json        # Sample building description
│   └── carbon_factor.json      # Sample carbon emission factors
│
├── scripts/                    # Core execution scripts
│   ├── dataLoader.py           # Load JSON; invoke initialization pipeline
│   ├── dataInitialization.py   # Instantiate Calculation, Building, function objects
│   ├── dataReadFromDB.py       # MySQL CRUD: read current carbon, history, factors
│   ├── energyCalculation.py    # Orchestrate the per-building quota calculation
│   ├── energyModification.py   # Apply heating/cooling energy split adjustments
│   └── intensityModification.py # Apply usage-intensity correction factors
│
├── utils/                      # OOP data model and utility toolkits
│   ├── building.py             # `Building` class: holds functions, computes quota
│   ├── function.py             # `function`, `Office`, `Hotel`, `Market`, `Garbage` classes
│   ├── dataStructure.py        # `Calculation` top-level container
│   ├── calculation.py          # Mid-year scenario adjustment logic
│   ├── placeInZone.py          # `judge_zone()`: province/city → zone int (0–3)
│   ├── standard.py             # `StandardData`, `HeatingStandardData`, `GarbageStandardData`
│   ├── unitConversion.py       # `unit_conversion(from, to)` helper
│   └── valueReplacement.py     # Enum-style mapping for energy type codes
│
├── test_scripts/               # Development helpers and data generalization scripts
├── main.py                     # Entry point for database-connected runs
├── mainCarbonQuota.py          # Entry point for local (file-only) runs
└── requirements.txt
```

---

## Data Model: Class Hierarchy

The engine models the calculation as a four-level hierarchy:

```
Calculation
└── Building  (one or more)
    ├── function  (office / hotel / retail / ...)
    │   └── StandardData
    ├── Garbage   (underground garage)
    │   └── GarbageStandardData
    └── HeatingStandardData  (only in Severe Cold/Cold zones)
```

### `Calculation`
Top-level container. Holds:
- `calculation_choice`: `1` = standard-based, `2` = historical-based
- `formerRecord`: previous year's calculated quota (if pulled from DB)
- `currentCarbon`: current year-to-date consumption (if mid-year)
- Entry point for mid-year adjustments in `calculation.py`

### `Building`
Represents one physical building:
```python
Building(
    buildingID   = 202,
    year         = 2022,
    province     = "北京",
    city         = "北京市",
    coolingEner  = ["电"],       # electricity for cooling
    heatingEner  = ["热水"],     # hot water for heating
    heatingType  = ["分栋供暖"], # per-building heating (vs. district)
)
```
After all functional areas are added, calling `.calculate_energy()` returns the weighted energy limit, and `.calculate_carbon(carbonFactor)` derives the carbon quota.

### `function` classes

| Class | Building type | Usage intensity parameter |
|---|---|---|
| `Office` | Office / Commercial Office | `timePerYear` (hours/year) |
| `Hotel` | Hotel (3-star and below, 4-star, 5-star) | `roomRentRate` (0–1), `roomRatio` |
| `Market` | Retail mall, supermarket | `timePerYear` (hours/year) |
| `Garage` | Underground parking | — (derived from parent building types) |

### Climate Zones

`judge_zone(province, city)` returns an integer:

| Code | Zone name | Example provinces |
|---|---|---|
| `0` | Severe Cold / Cold | Beijing, Hebei, Shaanxi, Xinjiang, Inner Mongolia |
| `1` | Hot Summer / Cold Winter | Shanghai, Zhejiang, Sichuan, Hubei, Chongqing |
| `2` | Hot Summer / Warm Winter | Guangdong, Fujian, Hainan |
| `3` | Mild | Yunnan |

Zone is determined first by city-level lookup (`data/CityandClimate.xlsx`, 731 cities), and falls back to province-level if the city is not found.

---

## Calculation Flow

```
JSON input
    │
    ▼
dataLoader.py → dataInitialization.py
    │  Builds: Calculation → Building → [function…] → Standard
    │
    ▼
energyCalculation.py
    │  For each function area:
    │    1. Look up energy limit from standard (kWh/m²)
    │    2. Apply usage-intensity modifier
    │  Weighted sum over all areas → building energy limit
    │
    ▼
energyModification.py
    │  Split total limit into heating / cooling / other
    │  using climate-zone split ratios from data/energyRatio.xlsx
    │
    ▼
calculate_carbon(carbonFactor)
    │  Multiply each energy stream by its carbon factor
    │  (auto unit-converts to kgCO₂/kWh via unitConversion.py)
    │
    ▼
calculation.py (if mid-year scenario)
    │  Adjust final quota based on year-to-date consumption ratio
    │
    ▼
Output: kgCO₂ (constraint value + target value)
        + energy limits per category (kWh)
```

---

## Standard Look-up Logic

`StandardData.search_standard()` resolves which standard to apply:

1. Check if the **province** has a registered standard → use it
2. Otherwise check if the **city** has its own local standard → use it
3. Fall back to  `"default"` (national standard **GB/T 51161-2015**)

The index lives in `data/standard.xlsx`, with columns: `place`, `buildingType`, `standardName`, `standardUnit`.

All local standard values are pre-normalised to the same tabular format as GB/T 51161-2015 so the same look-up code can handle any region.
