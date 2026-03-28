# Project Overview

## Purpose
The **Building Carbon Quota Engine** is an open‑source API designed to calculate annual carbon quotas and energy consumption limits for commercial and public buildings. It helps stakeholders set realistic carbon‑reduction targets, monitor real‑time emissions, and adapt to changes in carbon‑factor data.

## Key Features
- **Three quota calculation modes**: user‑defined, standard‑based, and historical‑data‑based.
- **Energy‑limit calculations** for heating, cooling, and other energy uses across major climate zones.
- **Dynamic usage‑intensity adjustments** for different building types (office, hotel, school, hospital, etc.).
- **Support for multiple energy sources**: electricity, natural gas, hot water, and district heating.
- **Three usage scenarios**: start‑of‑year planning, mid‑year regular check, and mid‑year update when carbon factors change.
- **Extensible JSON input** covering 35 provinces, 731 cities, and mixed‑use buildings.
- **Modular architecture** with clear separation of core logic, utility helpers, and external data layers.

## Adjusted Repository Structure (post‑sanitization)
```
.
├── data/                     # Standard threshold tables (CSV/Excel)
├── input/                    # Sample JSON configurations for local testing
├── scripts/                  # Core execution scripts
│   ├── dataLoader.py         # Load and deserialize input data
│   ├── dataReadFromDB.py     # Secure MySQL CRUD operations
│   ├── dataInitialization.py # Database schema setup (sanitized)
│   ├── energyCalculation.py  # Core energy‑quota calculations
│   ├── energyModification.py # Adjust energy baselines
│   └── intensityModification.py # Intensity‑based quota correction
├── test_scripts/             # General‑purpose test and data‑generation scripts
├── utils/                    # Utility toolkits
│   ├── building.py           # Building object model
│   ├── calculation.py        # Supporting calculation helpers
│   ├── dataStructure.py      # Core data structures (sanitized)
│   ├── function.py           # Functional‑area split definitions
│   ├── placeInZone.py        # Climate‑zone mapping algorithms
│   ├── standard.py           # Standard look‑up and cross‑indexing
│   ├── unitConversion.py     # Unit conversion utilities
│   └── valueReplacement.py   # Data cleaning / outlier handling
├── main.py                   # Database‑linked orchestration entry point
├── mainCarbonQuota.py        # CLI entry point for local calculations
└── requirements.txt          # Python dependencies
```

## Quick Start (for contributors)
1. **Clone the repository**
   ```bash
   git clone https://github.com/sheltonxiao/Building-Carbon-Quota-Engine.git
   cd Building-Carbon-Quota-Engine
   ```
2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Run a sample calculation**
   ```bash
   python mainCarbonQuota.py
   ```
   The script uses the sample JSON in `input/` and the carbon‑factor CSV in `data/`.

## Contribution Guidelines
- Keep the codebase Python 3.7‑compatible (as required by legacy dependencies).
- When adding new modules, place them under `utils/` and update the corresponding import paths.
- All new data files must be added to the `data/` directory and referenced in the documentation.
- Follow the existing coding style and include unit tests in `test_scripts/`.

---
*This document reflects the sanitized, open‑source version of the project and aligns with the latest repository layout.*
