# -*- coding: utf-8 -*-
"""
Created on Wed Feb  9 21:54:05 2022

@author: Tong
"""

import pandas as pd
import sys
import os
sys.path.append(os.path.abspath('..'))

STANDARD_NAME = "GBT2589-2020"

# Get the absolute path of the current file's directory
SELF_DIR = os.path.dirname(os.path.abspath(__file__))
# Get the root directory (parent of utils)
ROOT_DIR = os.path.dirname(SELF_DIR)
DATA_PATH = os.path.join(ROOT_DIR, "data", "unitConversion.xlsx")

try:
    UNIT_STANDARD = pd.read_excel(DATA_PATH,
                                  sheet_name = STANDARD_NAME,
                                  index_col = 0,
                                  engine = "openpyxl")
except Exception as e:
    print(f"Error loading {DATA_PATH}: {e}")
    # Fallback to local data folder if needed, but DATA_PATH should work now
    UNIT_STANDARD = pd.DataFrame()

def unit_conversion(source,target="kWh"):
    # Work log writes unit conversion process and used standards
    return UNIT_STANDARD.loc[target][source]

def carbon_unit_conversion(unit):
    factor = 1
    if unit.split("/")[1] != "kWh":
        factor *= unit_conversion(unit.split("/")[1],"kWh")
    if unit.split("CO2")[0] == "t":
        factor *= 1000
    return factor