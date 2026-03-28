# -*- coding: utf-8 -*-
"""
Created on Thu Feb 10 00:03:20 2022

@author: Tong
"""

from utils.standard import StandardData,GarbageStandardData

from utils.unitConversion import unit_conversion

import sys
import os
sys.path.append(os.path.abspath('..'))
import standard.scripts.intensityModification as IM


class Basefunction(object):
    def __init__(self, buildingType, area,inBuilding):
        self.buildingType = buildingType
        self.area = area
        self.inBuilding = inBuilding
        
class function(Basefunction):
    def __init__(self,buildingType,area,subtype1,subtype2,inBuilding):
        super().__init__(buildingType, area, inBuilding)
        self.subtype1 = subtype1
        self.subtype2 = subtype2
    
    def search_standard(self):
        self.standard = StandardData(self.inBuilding.province,self.inBuilding.city,
                                     self.buildingType)
        zone = self.inBuilding.zone
        self.standard.read_standard(zone)
        
    def read_standard(self):
        self.standardData = self.standard.get_data(self.subtype1,self.subtype2)
        if self.standard.standardUnit != "kWh":
            self.standardData /= unit_conversion(self.standard.standardUnit,"kWh")
    
    def modify(self):
        self.modifier = 1
    
    def calculate(self):
        # May need unit conversion
        self.modify()
        self.result = self.standardData * self.modifier
        
class Office(function):   
    def use_intensity(self,timePerYear = None, areaPerPerson = None):
        self.timePerYear = timePerYear
        self.areaPerPerson = areaPerPerson
        
    def modify(self):
        self.modifier = IM.office_modification(self.timePerYear,self.areaPerPerson)
        return self.modifier

class Hotel(function):   
    def use_intensity(self,roomRentRate = None, roomRatio = None):
        self.roomRentRate = roomRentRate
        self.roomRatio = roomRatio
        
    def modify(self):
        self.modifier = IM.hotel_modification(self.roomRentRate,self.roomRatio)
        return self.modifier
        
class Market(function):
    def use_intensity(self,timePerYear = None):
        self.timePerYear = timePerYear
        
    def modify(self):
        if self.subtype2 != "餐饮店":
            self.modifier = IM.market_modification(self.timePerYear,self.subtype2)
        else:
            self.modifier = 1
        return self.modifier
        
class Garbage(Basefunction):
    def search_standard(self):
        self.standard = GarbageStandardData(self.inBuilding.province,self.inBuilding.city,
                                            self.buildingType)
        self.standard.read_standard()
        
    def read_standard(self):
        if self.area == None or self.area == 0:
            print("No garage")
            return 0
        func = [each.buildingType for each in self.inBuilding.function]
        self.standardData = self.standard.get_data(func)
        