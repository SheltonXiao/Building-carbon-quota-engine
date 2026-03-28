# -*- coding: utf-8 -*-
"""
Created on Mon Feb 28 14:42:15 2022

@author: Tong
"""

import datetime
import sys
import os
sys.path.append(os.path.abspath('..'))
import standard.utils.dataStructure as DS
from standard.utils.valueReplacement import valueReplacement
from standard.scripts.dataReadFromDB import search_record_fromDB,read_former_record_fromDB,read_history_record_fromDB

V = valueReplacement()

def standard_calculation_initialization(load_dict):
    user_config = load_dict["user_config"]
    calculation = DS.Calculation(user_config["calculation_choice"])
    if user_config["calculation_choice"] == 1:
        building = standard_building_initialization(load_dict)
        calculation.add_building(building)
        
        formerRecord = search_record_fromDB(building)
        if formerRecord is not None:
            currentCarbon = read_former_record_fromDB(building)
            calculation.add_formerdata(formerRecord, currentCarbon)
    elif user_config["calculation_choice"] == 2:
        # Standard calculation is required to obtain split energy consumption
        building = standard_building_initialization(load_dict)
        calculation.add_building(building)
        historyRecord = read_history_record_fromDB(building)
        calculation.add_history(historyRecord)
    
    return calculation


def standard_building_initialization(load_dict):
    building_basic = load_dict["building_basic"]
    building_function = load_dict["building_function"]
    
    coolEner = V.EnergyDic.get(building_basic.get("cooling_energy",1),"电")
    heatEner = V.EnergyDic.get(building_basic.get("heating_energy",None),None)
    heatType = V.HeatDic.get(building_basic.get("heating_type",None),None)
    
    building = DS.Building(building_basic.get("building_id",None),
                           building_basic.get("year",datetime.date.today().year),
                           building_basic.get("province","default"),
                           building_basic.get("city",None),
                           [coolEner],
                           [heatEner],
                           [heatType],)
    
    if building.zone == 0:
        heatingStandard = DS.HeatingStandardData(building.province,
                                                 building.city,
                                                 building.heatingEner)
        functionFlag = heatingStandard.read_standard()
        building.add_heatingstandard(heatingStandard,functionFlag)
    
    for eachkey in building_function.keys():
        if eachkey in ["Garage","garage"]: # Garage
            continue
        func = building_function[eachkey]
        typ = func.get("function",None)
        if typ == 2: # Office
            new = DS.Office("办公",
                            func.get("area",0),
                            func.get("subtype1","A"),
                            V.OfficeSubtype2.get(func.get("subtype2",1),"商业办公"),
                            building)
            new.use_intensity(func.get("timePerYear",None),
                            func.get("areaPerPerson",None),)
        elif typ == 3: # Hotel
            new = DS.Hotel("宾馆酒店",
                           func.get("area",0),
                           func.get("subtype1","A"),
                           V.HotelSubtype2.get(func.get("subtype2",0),"三星级及以下"),
                           building)
            new.use_intensity(func.get("roomRentRate",None),
                            func.get("roomRatio",None),)
        elif typ == 1: # Market
            new = DS.Market("商业",
                           func.get("area",0),
                           func.get("subtype1","A"),
                           func.get("subtype2","购物中心"),
                           building)
            new.use_intensity(func.get("timePerYear",None),)
        else:
            print(eachkey+" Function field error")
            continue
        new.search_standard()
        building.add_function(new)
        
    garbage_data = building_function.get("Garage",None)
    if not garbage_data:
        garbage_data = building_function.get("garage",None)
    if garbage_data:
        garbage = DS.Garbage("车库",
                           garbage_data.get("area",None),
                           building)
        garbage.search_standard()
        building.add_garbage(garbage)
    return building

def history_building_initialization(load_dict):
    building_basic = load_dict["building_basic"]
    building_function = load_dict["building_function"]
    
    coolEner = V.EnergyDic.get(building_basic.get("cooling_energy",1),"电")
    heatEner = V.EnergyDic.get(building_basic.get("heating_energy",None),None)
    heatType = V.HeatDic.get(building_basic.get("heating_type",None),None)
    
    building = DS.Building(building_basic.get("building_id",None),
                           building_basic.get("year",datetime.date.today().year),
                           building_basic.get("province","default"),
                           building_basic.get("city",None),
                           [coolEner],
                           [heatEner],
                           [heatType],)
    for eachkey in building_function.keys():
        if eachkey in ["Garage","garage"]: # Garage
            continue
        func = building_function[eachkey]
        typ = func.get("function",None)
        new = DS.Basefunction(typ,
                              func.get("area",0),
                              building)
        building.add_function(new)
    return building