# -*- coding: utf-8 -*-
"""
Created on Thu Feb 10 00:01:22 2022

@author: Tong
"""

from utils.placeInZone import judge_zone

import numpy as np
import pandas as pd

import sys
import os
sys.path.append(os.path.abspath('..'))

import standard.scripts.energyModification as EM

class Building(object):
    def __init__(self, buildingID, year,
                 province, city, coolingEner, heatingEner, 
                 heatingType):
        self.buildingID = buildingID
        self.year = year
        for each in ["市","自治区","省"]:
            province = province.replace(each,"")
        self.province = province
        self.city = city
        self.coolingEner = coolingEner #only one
        self.heatingEner = heatingEner #only one
        self.heatingType = heatingType
        self.function = []
        self.area = np.array([])
        self.zone = judge_zone(self.province,self.city)
        
    def add_function(self,function):
        self.function.append(function)
        self.area = np.append(self.area,function.area)
    
    def add_garbage(self,garbage):
        self.garbage = garbage
        
    def add_heatingstandard(self,standard,heatFlag):
        self.heatingStandard = standard
        self.heatingFunctionFlag = heatFlag
        
    def add_funcenergylimit(self,energylimit):
        try:
            self.funcenergylimit = self.funcenergylimit.append(energylimit)
        except:
            self.funcenergylimit = energylimit
            
    def add_garbenergylimit(self,energylimit):
        self.garbenergylimit = energylimit
        
    def add_heatingenergylimit(self,energylimit):
        if self.heatingFunctionFlag:
            _heat = energylimit * np.expand_dims(self.area,
                                axis = 1) / self.area.sum()
            self.heatingenergylimit = _heat.sum(axis = 0)
        else:
            self.heatingenergylimit = energylimit
            
    def calculate_energy(self):
        #coolingenergy
        self._func = self.funcenergylimit * np.expand_dims(self.area,
                                axis = 1) / self.area.sum()
        func = self._func.sum(axis = 0)
        self._garb = self.garbenergylimit * np.expand_dims(self.area,
                                axis = 1) / self.area.sum()
        garb = self._garb.sum(axis = 0)
        self._coolingenergylimit = self._func + self._garb
        #heatingenergy(for 0)
        heat = self.heatingenergylimit if self.zone == 0 else 0
        self.energylimit = func + garb + heat
        return self.energylimit
    
    def calculate_carbon(self,carbonFactor):
        if self.zone in [2,3]:
            self.carbonlimit = self.energylimit * carbonFactor.loc[self.coolingEner].values.tolist()[0]
            self.heatingenergylimit = pd.Series([0,0],index = ["约束值","引导值"])
        elif self.zone == 1:
            modify = EM.modify_energy(self)
            self._carbon = pd.DataFrame()
            i = 0
            for each in modify.keys():
                self._carbon[each] = modify[each].sum(axis = 0) * carbonFactor.loc[each].values.tolist()[0]
                if i == 0:
                    self._coolingenergylimit = modify[each]
                else:
                    self.heatingenergylimit = modify[each].sum(axis = 0)
                i += 1
            self._carbon = self._carbon.T
            self.carbonlimit = self._carbon.sum(axis = 0)
        elif self.zone == 0:
            self._carbon = pd.DataFrame()
            cooling = self._coolingenergylimit.sum(axis = 0) * carbonFactor.loc[self.coolingEner].values.tolist()[0]
            self._carbon[self.coolingEner[0]] = cooling
            try:
                heating = self.heatingenergylimit * carbonFactor.loc[self.heatingEner].values.tolist()[0]
            except:
                print("No corresponding carbon emission factor: "+ self.heatingEner[0])
            self._carbon[self.heatingEner[0]] = heating
            self._carbon = self._carbon.T
            self.carbonlimit = self._carbon.sum(axis = 0)
            
        self.modify_cooling()
            
    def modify_cooling(self):
        modify = EM.modify_coolingenergy(self)
        self.coolingenergylimit = modify["cooling"].sum(axis = 0)
        self.otherenergylimit = modify["lighting"].sum(axis = 0)