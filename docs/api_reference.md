# API Reference

## Input JSON Schema

Every calculation starts with a JSON payload. The schema has three top-level keys:

```json
{
  "building_basic":    { ... },   // Building identity, location, energy types
  "building_function": { ... },   // One entry per functional area + garage
  "user_config":       { ... }    // Calculation mode
}
```

### `building_basic`

| Field | Type | Values | Notes |
|---|---|---|---|
| `building_id` | int | Any | Unique building identifier |
| `year` | int | e.g., `2022` | Defaults to current year |
| `province` | str | Chinese province name | Stripped of "省/市/自治区" automatically |
| `city` | str | Chinese city name | Used for city-level climate/standard lookup |
| `cooling_energy` | int | `1` = electricity | Non-heating energy source |
| `heating_energy` | int | `1`=electricity, `2`=natural gas, `3`=hot water, `null`=none | Heating energy source |
| `heating_type` | int | `1`=district, `2`=per-building | Required in Severe Cold/Cold zones |

### `building_function`

Each key is a **free-form label** for a functional area. The value is an object:

| Field | Type | Applies to | Notes |
|---|---|---|---|
| `function` | int | all | `1`=Market, `2`=Office, `3`=Hotel, `6`=Garage |
| `area` | float | all | Floor area in m² |
| `subtype1` | str | Office/Hotel/Market | Grade (e.g., `"A"`) |
| `subtype2` | int/str | Office, Hotel | Hotel star level or office sub-type |
| `timePerYear` | int | Office, Market | Annual operating hours for intensity correction |
| `roomRentRate` | float | Hotel | Room occupancy rate, 0–1 |
| `roomRatio` | float | Hotel | Ratio of guest rooms to total hotel area |

**Function type codes (`function` field):**

| Code | Type | Usage-intensity parameter |
|---|---|---|
| `1` | Market (retail, supermarket) | `timePerYear` (hours/year) |
| `2` | Office | `timePerYear` (hours/year) |
| `3` | Hotel | `roomRentRate`, `roomRatio` |
| `6` | Garage (underground) | — |

### `user_config`

| Field | Type | Values |
|---|---|---|
| `calculation_choice` | int | `1` = standard-based, `2` = historical-based |

---

## Carbon Factor File

Located at `input/carbon_factor.json`:

```json
{
  "unit": "kgCO2/kWh",
  "factor": {
    "电":    0.7035,
    "天然气": 0.1999,
    "煤":    0.36
  }
}
```

The denominator unit can be `kWh`, `kgce`, `GJ`, or `Nm³`. The engine converts to `kgCO2/kWh` automatically before any calculation. The numerator can be `kgCO2` or `tCO2` (the engine multiplies by 1000 for the latter).

---

## Core Classes

### `Building` (`utils/building.py`)

```python
class Building:
    def __init__(self,
                 buildingID, year,
                 province, city,
                 coolingEner,   # list, e.g. ["电"]
                 heatingEner,   # list, e.g. ["热水"] or [None]
                 heatingType):  # list, e.g. ["分栋供暖"]
        ...
    
    def add_function(self, function_obj): ...
    def add_garbage(self, garbage_obj): ...
    def add_heatingstandard(self, standard, heatFlag): ...
    
    def calculate_energy(self) -> pd.Series:
        """
        Returns weighted-average energy limit (kWh/m²) for the whole building.
        Accounts for functional area proportions.
        Columns: ["约束值", "引导值"]  (constraint, target)
        """
    
    def calculate_carbon(self, carbonFactor: pd.Series):
        """
        Converts energy limits to carbon quota (kgCO2).
        Handles three zone modes:
          zone 0 (Severe Cold/Cold): separate cooling + heating streams
          zone 1 (Hot Summer/Cold Winter): calls energyModification.modify_energy()
          zone 2/3 (Warm/Mild): cooling only, no heating
        After this call, the following attributes are populated:
          .carbonlimit         -> pd.Series (constraint, target)
          .heatingenergylimit  -> pd.Series
          .coolingenergylimit  -> pd.Series
          .otherenergylimit    -> pd.Series
        """
```

### `function` classes (`utils/function.py`)

All functional area classes inherit from `function(Basefunction)`:

```python
class function(Basefunction):
    def search_standard(self): # find StandardData for this location + type
    def read_standard(self):   # load values; auto unit-convert to kWh/m²
    def calculate(self):       # apply intensity modifier, store in self.result

class Office(function):
    def use_intensity(self, timePerYear=None, areaPerPerson=None): ...
    def modify(self):
        # Calls intensityModification.office_modification(timePerYear, areaPerPerson)
        # Returns a multiplier in [0, 1]

class Hotel(function):
    def use_intensity(self, roomRentRate=None, roomRatio=None): ...
    def modify(self):
        # Calls intensityModification.hotel_modification(roomRentRate, roomRatio)

class Market(function):
    def use_intensity(self, timePerYear=None): ...
    def modify(self):
        # Calls intensityModification.market_modification(timePerYear, subtype2)
        # Restaurants (餐饮店) are NOT corrected (modifier = 1)
```

### `StandardData` (`utils/standard.py`)

```python
class StandardData:
    def __init__(self, province, city, buildingType):
        # Resolves: province → city → default (national standard GB/T 51161-2015)
        # self.standardName: sheet name in data/data.xlsx
        # self.standardUnit: kWh, kgce, GJ, Nm³

    def read_standard(self, zone: int):
        # Loads the sheet from data/data.xlsx
        # For GB/T 51161-2015, selects the two columns
        # corresponding to the given climate zone (0-3)

    def get_data(self, subtype1: str, subtype2: str) -> pd.DataFrame:
        # Returns a 1-row DataFrame with columns ["约束值","引导值"]
```

### `judge_zone` (`utils/placeInZone.py`)

```python
def judge_zone(province: str, city: str = None) -> int:
    """
    Returns:
        0  Severe Cold / Cold (e.g. Beijing, Shaanxi, Xinjiang)
        1  Hot Summer / Cold Winter (e.g. Shanghai, Sichuan, Zhejiang)
        2  Hot Summer / Warm Winter (e.g. Guangdong, Hainan, Fujian)
        3  Mild (e.g. Yunnan)
    Priority: city-level lookup → province-level lookup → exception
    """
```

---

## Energy Split Ratios

After total energy limit is computed, `energyModification.py` splits it into three sub-categories using audit-derived ratios from `data/energyRatio.xlsx`:

### Heating vs. Non-heating (zones 1 and 3)

| Zone | Building type | Non-heating % | Heating % |
|---|---|---|---|
| Hot Summer / Cold Winter | Commercial | 95% | 5% |
| Hot Summer / Cold Winter | Hotel | 70% | 30% |
| Hot Summer / Cold Winter | Office | 85% | 15% |
| Mild | Commercial | 97% | 3% |
| Mild | Hotel | 82% | 18% |
| Mild | Office | 91% | 9% |

### Cooling vs. Other (within non-heating fraction)

| Zone | Building type | Cooling % | Other % |
|---|---|---|---|
| Severe Cold/Cold, HSCW, Mild | Commercial | 26.2% | 73.8% |
| Severe Cold/Cold, HSCW, Mild | Hotel | 33.4% | 66.6% |
| Severe Cold/Cold, HSCW, Mild | Office | 27.5% | 72.5% |
| Hot Summer / Warm Winter | Commercial | 26.5% | 73.5% |
| Hot Summer / Warm Winter | Hotel | 24.4% | 75.6% |
| Hot Summer / Warm Winter | Office | 25.9% | 74.1% |

---

## `data_loader` and `carbon_factor_loader` (`scripts/dataLoader.py`)

```python
def data_loader(filepath: str) -> list[Calculation]:
    """
    Reads a JSON file (single dict or list of dicts).
    For each entry, calls standard_calculation_initialization()
    to fully build the Calculation → Building → [function] tree.
    Returns a list of ready-to-calculate Calculation objects.
    """

def carbon_factor_loader(filepath: str) -> pd.Series:
    """
    Reads carbon_factor.json.
    Handles tCO2 → kgCO2 and non-kWh denominator conversions automatically.
    Returns a pd.Series indexed by energy type name (Chinese).
    """
```
