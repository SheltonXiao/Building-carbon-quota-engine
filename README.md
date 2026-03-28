<div align="center">
  <h1>🏭 Decarbonization / Building Carbon Quota Engine</h1>
  <p>
    <b>A robust, rule-based algorithmic engine for computing building energy consumption baselines and carbon emission limits.</b>
  </p>
  <p>
    <img src="https://img.shields.io/badge/Python-3.7-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/Pandas-Data_Processing-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas" />
    <img src="https://img.shields.io/badge/MySQL-Database-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL" />
  </p>
</div>

---

## 📖 Overview

> [!NOTE]
> **Historical Context:** This is a legacy personal technical project developed entirely within a **1-month sprint in 2022**. It was built against the technology landscape of that time, primarily relying on **Python 3.7** and strict dependency versions.

Built to tackle Environmental, Social, and Governance (ESG) modeling challenges in the Chinese commercial real estate sector, this proprietary engine calculates the strict **Carbon Emission Quota (Carbon Limit)** and target energy consumption parameters for public and commercial buildings.

## ✨ Core Capabilities

- **🌍 Geographical Climate Mapping:** Automatically categorizes buildings into their respective architectural climate zones (Severe Cold, Cold, Hot Summer/Cold Winter, Warm, etc.) based on provincial and city-level data.
- **🏢 Multi-Functional Area Splitting:** Handles complex, mixed-use commercial buildings. It divides limits proportionally across multiple functional parameters (e.g., Offices, Luxury Hotels, Retail Malls, Supermarkets, and Underground Garages).
- **♻️ Carbon Emission Translation:** Uses dynamically loaded carbon emission factors to accurately convert energy units (kWh for electricity, Nm³ for Natural Gas, GJ for heating) into unified carbon quotas (kgCO₂).
- **📊 Historical Data Calibration:** Integrates and analyzes past historical energy consumption from the database (or local CSV) to fine-tune constraint and baseline targets.
- **🔐 Hybrid Storage System:** Seamlessly switches between central MySQL databases and local CSV files. If no database is detected, it automatically falls back to local storage mode.

## 📁 Repository Architecture

```text
.
├── data/                  # Extensive standard threshold tables (Excel files)
├── input/                 # JSON configurations for local simulation & testing
├── scripts/               # Core execution scripts 
│   ├── dataLoader.py      # Input initialization and deserialization
│   ├── dataReadFromDB.py  # Secure DB interaction and CRUD logic
│   ├── energyCalculation.py # Algorithmic core for energy parsing
├── utils/                 # Utility toolkits
│   ├── building.py        # OOP wrapper for Building definitions
│   ├── function.py        # Functional area splits definitions
│   ├── placeInZone.py     # Climate zone mapping algorithms
│   └── standard.py        # Lookup and cross-indexing functions for standards
├── main.py                # Main orchestration entry point
└── requirements.txt       # Python environment dependencies
```

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have Python 3.7 installed. It is highly recommended to use a virtual environment. We strongly suggest sticking to `Python 3.7` or `Python 3.8` specifically to maintain strict compatibility with the locked `pandas==1.1.2` dependency, as future versions of pandas (2.0+) deprecate `.append()` commands used structurally within.

```bash
# Clone the repository
git clone https://github.com/sheltonxiao/Building-Carbon-Quota-Engine.git
cd Building-Carbon-Quota-Engine

# Install the required dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration (Database)
For production or database-connected execution, the engine relies on injected environment variables to keep credentials secure. Ensure these are set up before execution:

**Linux / macOS:**
```bash
export DB_HOST="your_db_url"
export DB_PORT="3306"
export DB_USER="your_user"
export DB_PASSWORD="your_password"
export DB_NAME="your_db_name"
```

**Windows (PowerShell):**
```powershell
$env:DB_HOST="your_db_url"
$env:DB_PORT="3306"
$env:DB_USER="your_user"
$env:DB_PASSWORD="your_password"
$env:DB_NAME="your_db_name"
```

### 3. Local Mode (Database-free)
The engine is designed to run out-of-the-box without a complex database setup. If the system fails to connect to MySQL, it automatically enters **LOCAL** mode:
- **Carbon Factors**: Loaded from `input/building_carbon_factors.csv` — configure this file with your building's carbon emission factors.
- **Calculation Results**: Saved to `data/calculation_results.csv`.

To run the sample calculation:
```bash
python mainCarbonQuota.py
```
*(Note: The repository includes a fully functional, de-sensitized sample input payload `input/calculation.json` and local factor files for testing.)*

## 🤝 Contribution & License
This personal project was constructed as a core algorithmic backbone for building carbon tracking, currently published as an open-source technical showcase piece. 

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details. For inquiries about the logic or contributions, feel free to open an issue or pull request.
