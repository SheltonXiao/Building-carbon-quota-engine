# -*- coding: utf-8 -*-
"""
Created on Tue Feb  8 19:36:31 2022

@author: Tong
"""
import pandas as pd
import json
import sys
import os

sys.path.append(os.path.abspath('..'))
from standard.utils.unitConversion import unit_conversion
from standard.scripts.dataInitialization import standard_calculation_initialization

def data_loader(filepath):
    with open(filepath,'r',encoding='utf-8') as load_f:
        load_lis = json.load(load_f)
    if type(load_lis) == dict:
        load_lis = [load_lis]
    
    calculation_lis = []
    for load_dict in load_lis:
        calculation = standard_calculation_initialization(load_dict)
        calculation_lis.append(calculation)
        
    return calculation_lis

def carbon_factor_loader(filepath):
    with open(filepath,'r') as load_f:
        load_dict = json.load(load_f)
    unit = load_dict["unit"]
    carbonFactor = pd.Series(load_dict["factor"])
    if unit.split("/")[1] != "kWh":
        carbonFactor *= unit_conversion(unit.split("/")[1],"kWh")
    if unit.split("CO2")[0] == "t":
        carbonFactor *= 1000
    return carbonFactor