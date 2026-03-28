# Getting Started

## Prerequisites

| Requirement | Notes |
|---|---|
| **Python 3.7 or 3.8** | The project uses `pandas==1.1.2` which calls `.append()` — deprecated in pandas 2.x. Stick to 3.7/3.8 for full compatibility. |
| **Git** | For cloning the repository |
| **MySQL (Optional)** | Required only for database mode. If absent, the engine automatically falls back to local CSV files. |

### Python dependency highlight

```text
pandas==1.1.2
numpy
openpyxl       # for reading .xlsx standard tables
mysql-connector-python  # only needed in database mode
```

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/sheltonxiao/Building-Carbon-Quota-Engine.git
cd Building-Carbon-Quota-Engine
```

### 2. Create a virtual environment (highly recommended)

=== "Windows (PowerShell)"

    ```powershell
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    ```

=== "macOS / Linux"

    ```bash
    python3.8 -m venv venv
    source venv/bin/activate
    ```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## Running in Local Mode (no database)

The engine ships with a de-sensitized sample payload and carbon factor file so you can run a full calculation without any database setup.

```bash
python mainCarbonQuota.py
```

This script reads from:

- `input/calculation.json` — building description and functional area breakdown
- `input/carbon_factor.json` — energy-to-carbon conversion factors

And writes the formatted output to the console:

```text
[Building 202 | Beijing | Severe Cold/Cold Zone]
  Carbon Quota (Constraint):  XXXX kgCO2
  Carbon Quota (Target):      XXXX kgCO2
  Heating Energy Limit (Constraint): XXXX kWh
  Cooling Energy Limit (Constraint): XXXX kWh
  Other Energy Limit (Constraint):   XXXX kWh
```

---

## Running in Database Mode

### Environment variables

Set the following before running `main.py`:

=== "Windows (PowerShell)"

    ```powershell
    $env:DB_HOST="your_db_url"
    $env:DB_PORT="3306"
    $env:DB_USER="your_user"
    $env:DB_PASSWORD="your_password"
    $env:DB_NAME="your_db_name"
    ```

=== "macOS / Linux"

    ```bash
    export DB_HOST="your_db_url"
    export DB_PORT="3306"
    export DB_USER="your_user"
    export DB_PASSWORD="your_password"
    export DB_NAME="your_db_name"
    ```

### Run

```bash
python main.py
```

The engine will:

1. Connect to MySQL and read the current year's carbon consumption and any former calculation records for each building.
2. Determine the appropriate usage scenario (year-start / mid-year regular / mid-year update) automatically based on what records are present.
3. Write the updated quota back to the `carbon_quota` table.

---

## Fallback Behaviour

If the database connection fails (or is not configured), the engine prints a warning and automatically switches to **LOCAL mode**:

- Carbon factors are loaded from `input/carbon_factor.json`
- Results are printed to stdout (no database writes)

This makes it safe to test without a live database.

---

## Updating Carbon Factors

Carbon factors are stored in `input/carbon_factor.json`:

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

> **Note**: Internally the engine always works in `kgCO2/kWh`. If your factor file uses `tCO2/kWh` or `kgCO2/Nm³` or `kgCO2/GJ`, set `"unit"` accordingly and the engine will convert automatically via `unit_conversion()`.

Supported unit denominator conversions (via `GB/T 2589-2020`):

| From | To | Factor |
|---|---|---|
| kgce | kWh | 2.93 |
| GJ | kWh | 277.78 |
| Nm³ (natural gas) | kWh | 10.55 |
