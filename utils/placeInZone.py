# -*- coding: utf-8 -*-
"""
Created on Sun Feb  6 19:30:02 2022
# Building Climate Zoning Standard GB50178-93
# Down to the city
@author: Tong
"""
import sys
import os
import pandas as pd

sys.path.append(os.path.abspath('..'))

# 0:Severe cold and cold area, 1:Hot summer and cold winter area, 2:Hot summer and warm winter area, 3:Mild area
PROVINCE_IN_ZONE = {
    0:
        ["黑龙江","吉林","内蒙古","陕西","山西",
         "河北","北京","天津","山东","宁夏",
         "新疆","甘肃","西藏","青海",
         "河南","陕西"],
    1:
        ["上海","浙江","江西","湖北","湖南",
         "四川","安徽","江苏","重庆","贵州"],
    2:
        ["海南","台湾",
         "广东","广西","福建"],
    3:
        ["云南",]
    }
    
# Get the absolute path of the current file's directory
SELF_DIR = os.path.dirname(os.path.abspath(__file__))
# Get the root directory (parent of utils)
ROOT_DIR = os.path.dirname(SELF_DIR)
DATA_PATH = os.path.join(ROOT_DIR, "data", "CityandClimate.xlsx")

try:
    CITY_IN_ZONE = pd.read_excel(DATA_PATH, index_col=None, engine="openpyxl")
except Exception as e:
    print(f"Error loading {DATA_PATH}: {e}")
    CITY_IN_ZONE = pd.DataFrame()
    
def judge_zone(province: str, city: str = None) -> int:
    """
    Determine climate zone based on province name (approximate)

    Parameters
    ----------
    province : str
        Province name, excluding "Province", "City", etc.
    ciry : str
        City name, including "City" etc. by default.

    Returns
    -------
    int
        0:Severe cold/cold, 1:Hot summer/cold winter, 2:Hot summer/warm winter, 3:Mild.

    """
    if city == None:
        for zone in PROVINCE_IN_ZONE.keys():
            if province in PROVINCE_IN_ZONE[zone]:
                return zone
    else:
        subdf = CITY_IN_ZONE[CITY_IN_ZONE["Province"] == province]
        try:
            return int(subdf[subdf["City"] == city]["Region"].values.tolist()[0])
        except:
            return int(subdf[subdf["City"] == city[:-1]]["Region"].values.tolist()[0])
    
