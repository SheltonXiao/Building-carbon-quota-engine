# 🏭 Building Carbon Quota Engine

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.7%2B-blue?logo=python)](https://www.python.org)
[![Pandas](https://img.shields.io/badge/Pandas-1.1.2-150458?logo=pandas)](https://pandas.pydata.org)
[![MySQL](https://img.shields.io/badge/MySQL-Optional-4479A1?logo=mysql)](https://www.mysql.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

</div>

> **A rule-based algorithmic engine for computing building energy consumption baselines and carbon emission quotas for public and commercial buildings across China.**

---

## What Is This?

The **Building Carbon Quota Engine** is a Python-based API that calculates annual carbon emission quotas and energy consumption limits for buildings in China. It was built to address a core ESG problem in the commercial real estate sector: how to systematically and accurately determine how much carbon a building *should* be allowed to emit, given:

- where it is located (climate zone)
- what it is used for (office, hotel, retail mall, etc.)
- how intensively it is used (operating hours, occupancy rate)
- what energy sources it consumes (electricity, natural gas, district hot water)

The engine supports three calculation modes:

| Mode | When to use |
|---|---|
| **Standard-based** | Automatically look up national/local energy standards (GB/T 51161-2015, etc.) to compute allowances |
| **Historical-based** | Use the building's past carbon consumption to derive a data-driven quota |
| **User-defined** | Directly inject a custom quota value |

It also handles three real-world usage scenarios:

| Scenario | Description |
|---|---|
| **Year-start** | At the beginning of the year, establish the annual quota |
| **Mid-year regular** | During the year, check remaining allowance against actual consumption |
| **Mid-year update** | When a carbon emission factor changes mid-year, recalculate remaining quota |

---

## Key Features

- 🌍 **Geographical climate mapping** — 35 provinces, 731 cities automatically mapped to four climate zones (Severe Cold/Cold, Hot Summer/Cold Winter, Hot Summer/Warm Winter, Mild)
- 🏢 **Mixed-use building support** — split energy allowances proportionally across Office, Hotel, Retail, Supermarket, and Underground Garage functional areas
- ♻️ **Multi-energy carbon translation** — convert electricity (kWh), natural gas (Nm³), and district heating (GJ) to unified kgCO₂ using dynamically loaded carbon factors
- 📊 **Usage intensity correction** — adjust standard quota values based on actual operating hours or hotel room occupancy rate
- 🔐 **Hybrid storage** — seamlessly falls back from MySQL to local CSV files if no database connection is available

---

## How to Navigate This Documentation

| Section | Contents |
|---|---|
| [Getting Started](getting_started.md) | Installation, dependencies, local vs. database mode |
| [Architecture](architecture.md) | Three-layer system design, class hierarchy, data flow |
| [API Reference](api_reference.md) | `Building`, `function`, `Calculation` classes; input JSON schema; carbon factor format |
| [Usage Examples](usage_examples.md) | Full worked examples with sample JSON, CLI commands, and expected output |

---

## Background

This project was developed in a **one-month sprint in 2022** as an internal algorithmic backbone for building carbon tracking and has since been open-sourced as a technical showcase. It is intentionally designed to:

- Run fully offline using only local Excel/CSV data
- Be extensible: adding a new local standard means adding one Excel sheet and an entry to the index table
- Remain transparent: every quota value is traceable to the specific standard and formula that produced it
