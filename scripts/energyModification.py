# -*- coding: utf-8 -*-
"""
Created on Wed Feb  9 23:13:58 2022

@author: Tong
"""
import pandas as pd
import sys
import os
sys.path.append(os.path.abspath('..'))

try:
    MODIFIER_1 = pd.read_excel(os.path.join(os.path.abspath(".."),"data//elecGasRatio.xlsx"),
                             sheet_name = "1",
                             index_col = 0)
    MODIFIER_COOL = pd.read_excel(os.path.join(os.path.abspath(".."),"data//energyRatio.xlsx"),
                                  sheet_name = "Sheet1",
                                  index_col = None)
except:
    MODIFIER_1 = pd.read_excel(os.path.join(os.path.abspath("."),"data//elecGasRatio.xlsx"),
                             sheet_name = "1",
                             index_col = 0)
    MODIFIER_COOL = pd.read_excel(os.path.join(os.path.abspath("."),"data//energyRatio.xlsx"),
                                  sheet_name = "Sheet1",
                                  index_col = None)

def modify_energy(building):
    buildingType = [each.buildingType for each in building.function]
    modifier = MODIFIER_1.loc[buildingType]
    modifier.columns = [building.heatingEner[0] if each == "其它" else each for each in modifier.columns]
    modify = dict()
    for each in modifier.columns:
        modify[each] = modifier[[each]].values*building._func + modifier[[each]].values*building._garb
    return modify
        
def modify_coolingenergy(building):
    modifier = MODIFIER_COOL[MODIFIER_COOL["zone"] == building.zone]
    modifier.index = modifier["type"]
    modifier = modifier[["cooling","lighting"]]
    modifier = modifier.loc[building._coolingenergylimit.index]
    modify = dict()
    for each in modifier.columns:
        modify[each] = modifier[[each]].values*building._coolingenergylimit
    return modify