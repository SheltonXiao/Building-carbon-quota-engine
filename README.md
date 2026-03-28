<div align="center">
  <h1>🏭 Building Carbon Quota Engine</h1>
  <p>
    <b>A rule-based algorithmic engine for computing building energy consumption baselines and carbon emission quotas for public and commercial buildings.</b>
  </p>
  <p>
    <a href="https://sheltonxiao.github.io/Building-Carbon-Quota-Engine/"><img src="https://img.shields.io/badge/📚_Online_Docs-Available-brightgreen?style=for-the-badge" alt="Online Docs" /></a>
    <img src="https://img.shields.io/badge/Python-3.7%2F3.8-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/Pandas-1.1.2-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas" />
    <img src="https://img.shields.io/badge/MySQL-Optional-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL" />
    <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="MIT License" />
  </p>
</div>

---

> [!NOTE]
> This project was developed in a **1-month sprint in 2022** as an internal algorithmic backbone for building carbon tracking, and has since been sanitized and open-sourced as a technical showcase. It targets **Python 3.7/3.8** due to its dependency on `pandas==1.1.2`.

## 📖 Overview

Built to address ESG modeling challenges in the Chinese commercial real estate sector, this engine calculates **Carbon Emission Quotas** and energy consumption limits for public and commercial buildings. It supports:

- **Three calculation modes**: standard-based (national/local regulations), historical-data-based (80th percentile of past consumption), and user-defined
- **Three usage scenarios**: year-start planning, mid-year regular check, and mid-year update when carbon factors change
- **35 provinces, 731 cities** automatically mapped to four climate zones
- **Mixed-use buildings**: proportional energy-limit splits across Office, Hotel, Retail, Supermarket, and Garage functional areas
- **Multi-energy carbon translation**: electricity (kWh), natural gas (Nm³), district hot water (GJ) → unified kgCO₂

## ✨ Core Capabilities

- **🌍 Climate Zone Mapping** — `judge_zone(province, city)` resolves any of 731 Chinese cities to one of four thermal performance zones (Severe Cold/Cold, Hot Summer/Cold Winter, Hot Summer/Warm Winter, Mild) using `data/CityandClimate.xlsx`
- **🏢 Multi-Functional Area Splitting** — handles mixed-use complexes; each functional area has its own standard look-up, usage-intensity correction, and area-weighted contribution to the building total
- **♻️ Carbon Emission Translation** — dynamically loaded factors auto-converted to `kgCO₂/kWh` regardless of input unit (kgce, GJ, Nm³)
- **📊 Historical Data Calibration** — 80th-percentile of historical consumption as quota baseline when ≥3 years of records exist; mean otherwise
- **🔐 Hybrid Storage** — seamlessly falls back from MySQL to local JSON/CSV files with no code changes needed

## 📁 Repository Architecture

```text
.
├── data/                       # Standard threshold tables (Excel files)
│   ├── standard.xlsx           # Index: which standard applies per location/type
│   ├── data.xlsx               # Energy limit values, multi-sheet
│   ├── CityandClimate.xlsx     # City → climate zone lookup (731 cities)
│   ├── energyRatio.xlsx        # Heating / cooling / other split ratios
│   ├── heatingstandard.xlsx    # Heating standard index
│   ├── heatingdata.xlsx        # Heating standard values
│   ├── garbagestandard.xlsx    # Underground garage standard index
│   ├── garbagedata.xlsx        # Garage energy limit values
│   └── unitConversion.xlsx     # Conversion factors (GB/T 2589-2020)
├── input/                      # Sample JSON inputs for local testing
│   ├── calculation.json        # Sample mixed-use building description
│   └── carbon_factor.json      # Sample carbon emission factors
├── scripts/                    # Core execution scripts
│   ├── dataLoader.py           # Load JSON; invoke initialization pipeline
│   ├── dataInitialization.py   # Build Calculation → Building → function tree
│   ├── dataReadFromDB.py       # MySQL CRUD: read carbon data, history, factors
│   ├── energyCalculation.py    # Orchestrate per-building quota calculation
│   ├── energyModification.py   # Apply heating/cooling energy split adjustments
│   └── intensityModification.py # Apply usage-intensity correction factors
├── utils/                      # OOP data model and utility toolkits
│   ├── building.py             # `Building` class: holds functions, computes quota
│   ├── function.py             # `Office`, `Hotel`, `Market`, `Garage` classes
│   ├── dataStructure.py        # `Calculation` top-level container
│   ├── calculation.py          # Mid-year scenario adjustment logic
│   ├── placeInZone.py          # `judge_zone()`: province/city → zone int (0–3)
│   ├── standard.py             # `StandardData`, `HeatingStandardData`, etc.
│   ├── unitConversion.py       # `unit_conversion(from, to)` helper
│   └── valueReplacement.py     # Enum-style mapping for energy type codes
├── test_scripts/               # Development and data generalization scripts
├── main.py                     # Entry point for database-connected runs
├── mainCarbonQuota.py          # Entry point for local (file-only) runs
└── requirements.txt
```

## 🚀 Getting Started

### Prerequisites

Python **3.7 or 3.8** is strongly recommended. `pandas==1.1.2` (used internally) calls `.append()` which is removed in pandas 2.x.

### Quick Start (Local Mode — no database required)

```bash
# Clone
git clone https://github.com/sheltonxiao/Building-Carbon-Quota-Engine.git
cd Building-Carbon-Quota-Engine

# Set up a virtual environment (recommended)
python -m venv venv
# Windows:  .\venv\Scripts\Activate.ps1
# macOS/Linux: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run sample calculation
python mainCarbonQuota.py
```

The sample run uses `input/calculation.json` (a Beijing mixed-use complex) and `input/carbon_factor.json`. Results are printed to the console.

### Database Mode

Set the following environment variables, then run `python main.py`:

```bash
# Linux / macOS
export DB_HOST="your_db_url"
export DB_PORT="3306"
export DB_USER="your_user"
export DB_PASSWORD="your_password"
export DB_NAME="your_db_name"
```

```powershell
# Windows PowerShell
$env:DB_HOST="your_db_url"; $env:DB_PORT="3306"
$env:DB_USER="your_user"; $env:DB_PASSWORD="your_password"; $env:DB_NAME="your_db_name"
```

If the connection fails, the engine automatically falls back to local mode.

## 📚 Documentation

Full documentation (architecture, API reference, worked examples) is available at:

**👉 [https://sheltonxiao.github.io/Building-Carbon-Quota-Engine/](https://sheltonxiao.github.io/Building-carbon-quota-engine/)**

## 🤝 Contribution & License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details. For questions about the logic or contributions, feel free to open an issue or pull request.
