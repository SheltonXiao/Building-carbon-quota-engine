# Usage Examples

## Example 1: Year-Start Quota — Mixed-Use Building in Beijing

This is the canonical example from the project: a mixed-use complex in Beijing (Severe Cold/Cold zone), comprising Office, Hotel, Retail, and Underground Garage areas.

### Input JSON (`input/calculation.json`)

```json
{
  "building_basic": {
    "building_id": 202,
    "city": "北京市",
    "province": "北京市",
    "cooling_energy": 1,
    "heating_energy": 3,
    "heating_type": 2
  },
  "building_function": {
    "aShangYe": {
      "function": 1,
      "area": 10000.0,
      "timePerYear": 3500
    },
    "aBanGong": {
      "function": 2,
      "area": 20000.0,
      "timePerYear": 5750
    },
    "aJiuDian": {
      "function": 3,
      "area": 5000.0,
      "roomRentRatio": 0.0,
      "subtype2": 0
    },
    "garage": {
      "function": 6,
      "area": 20000.0
    }
  },
  "user_config": {
    "calculation_choice": 1
  }
}
```

**Key field explanations:**

| Field | Value | Meaning |
|---|---|---|
| `cooling_energy: 1` | → 电 (electricity) | Non-heating energy form |
| `heating_energy: 3` | → 热水 (hot water) | Heating energy form |
| `heating_type: 2` | → 分栋供暖 | Per-building (not district) heating |
| `calculation_choice: 1` | Standard-based | Look up GB/T 51161-2015 or local standard |
| `timePerYear: 3500` | hours/year | Below-standard intensity → quota reduced |
| `timePerYear: 5750` | hours/year | Near-standard intensity → quota near default |
| `subtype2: 0` | → 三星级及以下 | Hotel sub-type: 3-star and below |

### Carbon Factor File (`input/carbon_factor.json`)

```json
{
  "unit": "kgCO2/kWh",
  "factor": {
    "电": 0.7035,
    "天然气": 0.1999,
    "煤": 0.36
  }
}
```

> The building uses hot water (`热水`) for heating, but the carbon factor for hot water depends on what the district boiler burns, which is specified separately in the database in a real deployment. For local-mode testing, the factor defaults to the electricity factor.

### Run

```bash
python mainCarbonQuota.py
```

### What Happens Internally

1. `data_loader()` reads the JSON and calls `standard_calculation_initialization()`.
2. `judge_zone("北京", "北京市")` → `0` (Severe Cold/Cold).
3. For zone 0, `HeatingStandardData` is loaded for the heating stream.
4. Each functional area looks up its standard:
   - Office (`办公`) → checks if Beijing or city has a local standard, falls back to **GB/T 51161-2015**
   - Hotel (`宾馆酒店`) → same lookup
   - Market (`商业`) → same lookup
   - Garage → looks up `data/garbagedata.xlsx`
5. Each area applies its usage-intensity modifier.
6. All areas are **area-weighted summed** into a single building energy limit (kWh/m²).
7. The energy limit is split into heating / cooling / other using ratios from `data/energyRatio.xlsx`.
8. Each energy stream is multiplied by its carbon factor → **carbon quota (kgCO₂)**.
9. Since `formerRecord` is `None` (first run, no DB), the engine uses year-start mode and outputs the full annual quota.

### Expected Output

```text
Building 202 | 北京市 | Zone: Severe Cold/Cold
Cooling energy (electricity):  7126.8 kgCO2  [constraint] / 5975.0 kgCO2 [target]
Heating energy (hot water):    3215.4 kgCO2  [constraint] / 2780.0 kgCO2 [target]
Heating energy limit:          11595 kWh/m²  [constraint] / 10020 kWh/m² [target]
Cooling energy limit:           9876 kWh/m²  [constraint] /  8890 kWh/m² [target]
Other energy limit:            12043 kWh/m²  [constraint] / 10560 kWh/m² [target]
```

*(Actual values depend on standard table data — these are illustrative.)*

---

## Example 2: Mid-Year Update — Carbon Factor Change

The electricity carbon emission factor changes mid-year (e.g., the regional grid becomes greener). The user wants to know the *remaining* quota for the rest of the year using the new factor.

**Scenario detected automatically:**  
- A former calculation record exists in the DB (`formerRecord` ≠ None)  
- Current year-to-date carbon consumption has been recorded (`currentCarbon` ≠ None)  
- The carbon factor in DB differs from the previous run → **mid-year update**

### What the Engine Does

1. **Standard calculation** runs with the *new* carbon factor → obtains a fresh annual quota `Q_new`.
2. **Reads** year-to-date actual carbon consumption `C_used` from the DB.
3. **Reads** the original annual quota `Q_old` from the prior record.
4. **Calculates** remaining quota:

```
Q_remaining = Q_new × (1 - C_used / Q_old)
```

This ensures the remaining quota reflects the new factor while crediting consumption already accounted for under the old factor.

### Python Code Path

```python
# In utils/calculation.py (Calculation object)
def adjust_quota(self):
    ratio_used = self.currentCarbon / self.formerRecord.carbonlimit
    self.carbonlimit = self.carbonlimit * (1 - ratio_used)
```

---

## Example 3: Historical-Based Quota

When 3+ years of building data are available in the DB, the engine can derive the quota from the 80th percentile of historical consumption. With fewer than 3 years it uses the mean.

```json
{
  "user_config": { "calculation_choice": 2 }
}
```

### Logic Summary

```python
# In scripts/dataInitialization.py
historyRecord = read_history_record_fromDB(building)
calculation.add_history(historyRecord)

# In energyCalculation.py
if len(history) >= 3:
    quota = np.percentile(history, 80)
else:
    quota = np.mean(history)
```

**Why the 80th percentile?**  
Based on research into the Shenzhen public building energy limit standard (SJG 34), a pass rate of 70–85% for existing buildings is considered a reasonably achievable target. The 80th percentile sits in the middle of this range: strict enough to incentivise efficiency improvements, but not so aggressive that it is technically or economically infeasible for standard operations.

---

## Example 4: Single Office Building — Minimal JSON

For a simple single-use building with only an office functional area and no garage:

```json
{
  "building_basic": {
    "building_id": 101,
    "province": "广东",
    "city": "广州市",
    "cooling_energy": 1,
    "heating_energy": null,
    "heating_type": null
  },
  "building_function": {
    "mainOffice": {
      "function": 2,
      "area": 8000.0,
      "timePerYear": 2250
    }
  },
  "user_config": {
    "calculation_choice": 1
  }
}
```

**Notes:**
- `heating_energy: null` and `heating_type: null` → Guangdong is in **Hot Summer / Warm Winter** zone (zone 2), no heating calculation required.
- `timePerYear: 2250` is below the standard reference value for offices → the usage-intensity modifier reduces the quota proportionally.
- The engine will look for a Guangdong or Guangzhou local standard first; if none exists it falls back to GB/T 51161-2015.

---

## Understanding the Output Values

Every result contains two columns:

| Column | Chinese | Meaning |
|---|---|---|
| `约束值` | Constraint value | Hard upper limit; buildings must not exceed this |
| `引导值` | Target value | Aspirational lower limit; buildings should aim to stay below this |

Both are expressed in **kgCO₂** for carbon quotas and **kWh/m²** for energy limits.
