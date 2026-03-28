# -*- coding: utf-8 -*-
"""
Created on Wed Feb  9 13:28:17 2022

@author: Tong
"""
import pandas as pd
#import numpy as np
import sys
import os
sys.path.append(os.path.abspath('..'))

from standard.utils.unitConversion import unit_conversion

def energy_calculation(building):
    for eachfunc in building.function:
        energylimit = function_calculation(eachfunc)
        building.add_funcenergylimit(energylimit)

    garEnergylimit = garbage_calculation(building.garbage)
    building.add_garbenergylimit(garEnergylimit)
    
    if building.zone == 0:
        heatingEnergylimit = heating_calculation(building)
        building.add_heatingenergylimit(heatingEnergylimit)

    energylimit = building.calculate_energy()
    return energylimit

def function_calculation(function):
    function.read_standard()
    function.calculate()
    return function.result

def garbage_calculation(garbage):
    a = garbage.read_standard()
    if a != None:
        return 0
    return garbage.standardData

def heating_calculation(building):
    if not building.heatingFunctionFlag:
        data = building.heatingStandard.get_data(building.heatingType)
    else:
        for eachfunc in building.function:
            building.heatingStandard.get_data_with_function(building.heatingType,eachfunc)
        data = building.heatingStandard.data
    if building.heatingStandard.standardUnit != "kWh":
        data /= unit_conversion(building.heatingStandard.standardUnit,"kWh")
    return data

def history_energy_calculation(calculation):
    df = pd.Series()
    if calculation.history is None:
        df["约束值"] = -9999 # np.NaN
    elif len(calculation.history) >= 3:
        df["约束值"] = calculation.history["Carbon_total"].quantile(0.8)
        df["引导值"] = calculation.history["Carbon_total"].quantile(0.6)
    else:
        df["约束值"] = calculation.history["Carbon_total"].mean()
    calculation.building.carbonlimit = df