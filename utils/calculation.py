# -*- coding: utf-8 -*-
"""
Created on Wed Mar 16 10:35:04 2022

@author: Tong
"""
import sys
import os
sys.path.append(os.path.abspath('..'))
from standard.scripts.energyCalculation import energy_calculation,history_energy_calculation

class Calculation(object):
    def __init__(self,choice):
        self.choice = choice
        
    def add_building(self,building):
        self.building = building
        self.FORMER = False
    
    def add_history(self,history):
        self.history = history
        
    def add_formerdata(self,formerdata, currentCarbon = None):
        self.formerdata = formerdata
        self.currentCarbon = currentCarbon
        if self.currentCarbon is not None:
            self.FORMER = True
            self.currentCarbon = currentCarbon
            self._data_ratio()
        
    def _data_ratio(self):
        former = self.formerdata["Intensity_baseline"].values.tolist()[0]
        self.current = self.currentCarbon["Carbon_total"].values.tolist()[0]/self.building.area.sum()
        self.ratio = 1 - (self.current / former)
        if self.ratio < 0:
            self.ratio = 1
    
    def start_calculation(self, carbonFactor = None):
        if self.choice == 1:
            c = energy_calculation(self.building)
            self.building.calculate_carbon(carbonFactor)
            self.calculationInfo = self.building.function[0].standard.standardName
        elif self.choice == 2:
            c = energy_calculation(self.building)
            self.building.calculate_carbon(carbonFactor)
            history_energy_calculation(self)
            info = "no history data" if self.history is None else \
                   "base on %s year history records" % len(self.history)
            self.calculationInfo = info
            
    def check_and_modify(self):
        if self.choice == 1:
            if self.FORMER:
                if self.ratio == 1:
                    pass
                else:
                    modify = self.ratio*self.building.carbonlimit + self.current
                    if int(modify[0]) == self.formerdata["Intensity_baseline"].values.tolist()[0]:
                        pass
                    # Only useful for constraint values, as they were originally filled
                        self.building.carbonlimit = modify