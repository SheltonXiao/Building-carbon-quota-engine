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

try:
    UNIT_STANDARD = pd.read_excel(os.path.join(os.path.abspath(".."),"data//unitConversion.xlsx"),
                                  sheet_name = STANDARD_NAME,
                                  index_col = 0)
except:
    UNIT_STANDARD = pd.read_excel(os.path.join(os.path.abspath("."),"data//unitConversion.xlsx"),
                                  sheet_name = STANDARD_NAME,
                                  index_col = 0)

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