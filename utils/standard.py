# -*- coding: utf-8 -*-
"""
Created on Mon Jan 24 14:34:04 2022

@author: Tong
"""

import os
import pandas as pd
import numpy as np
import warnings
warnings.simplefilter("ignore", UserWarning)

try:
    STANDARD = pd.read_excel(os.path.join(os.path.abspath('..'),"data//standard.xlsx"),index_col = None)
except:
    STANDARD = pd.read_excel(os.path.join(os.path.abspath('.'),"data//standard.xlsx"),index_col = None)
    
try:
    GSTANDARD = pd.read_excel(os.path.join(os.path.abspath('..'),"data//garbagestandard.xlsx"),index_col = None)
except:
    GSTANDARD = pd.read_excel(os.path.join(os.path.abspath('.'),"data//garbagestandard.xlsx"),index_col = None)

try:
    HSTANDARD = pd.read_excel(os.path.join(os.path.abspath('..'),"data//heatingstandard.xlsx"),index_col = None)
except:
    HSTANDARD = pd.read_excel(os.path.join(os.path.abspath('.'),"data//heatingstandard.xlsx"),index_col = None)
    
class StandardData(object):
    def __init__(self,province,city,buildingType):
        """buildingType is the type of the first field"""
        self.place = "_".join([province,city])
        self.buildingType = buildingType
        self.S = STANDARD
        self.standardName,self.standardUnit = self.search_standard()
        
    def search_standard(self):
        S = self.S
        place = S["place"].unique()
        if self.place.split("_")[0] in place:
            p = self.place.split("_")[0]
        elif self.place.split("_")[1] in place:
            p = self.place.split("_")[1]
        elif self.place.split("_")[1][:-1] in place: #exclude shi
            p = self.place.split("_")[1][:-1]
        else:
            p = "default"
        buildingType = S[S["place"] == p]["buildingType"].unique()
        b = self.buildingType if self.buildingType in buildingType else "default"
        return (S[S["place"] == p][S["buildingType"] == b]["standardName"].values.tolist()[0],
                S[S["place"] == p][S["buildingType"] == b]["standardUnit"].values.tolist()[0])
    
    def read_standard(self,zone):
        if self.standardName == "GB T 51161-2015":
            standard = pd.read_excel(os.path.join(os.path.abspath('.'),"data//data.xlsx"), 
                                          sheet_name = self.standardName, 
                                          index_col = None,
                                          header = 1,
                                          usecols="A:C,"+chr(ord("D")+zone*2)+","+chr(ord("E")+zone*2))
            standard.columns = [each.split(".")[0] for each in standard.columns]
        else:
            standard = pd.read_excel("./data/data.xlsx", 
                                          sheet_name = self.standardName, 
                                          index_col = None)
        if self.buildingType in ["办公","宾馆酒店","商业"]:
            self.standard = standard[standard["type"]==self.buildingType]
        else:
            print("Function field error, unable to look up table")
            self.standard = standard
            
    def get_data(self,subtype1,subtype2):
        standard = self.standard
        try:
            self.data = standard[standard["subtype1"] == 
                                 subtype1][standard["subtype2"] == 
                                           subtype2].iloc[:,3:]
            self.data.index = [self.buildingType]
        except:
            print("Function sub-field error, unable to look up table")
        return self.data

class GarbageStandardData(StandardData):
    def __init__(self,province,city,buildingType):
        self.place = "_".join([province,city])
        self.buildingType = buildingType
        self.S = GSTANDARD
        self.standardName,self.standardUnit = self.search_standard()
    
    def read_standard(self):
        standard = pd.read_excel("./data/garbagedata.xlsx", 
                                 sheet_name = self.standardName, 
                                 index_col = 0)
        
        self.standard = standard
    
    def get_data(self,functype):
        self.data = self.standard.loc[functype]
        return self.data
    
class HeatingStandardData(StandardData):
    def __init__(self,province,city,heatingEner):
        self.place = "_".join([province,city])
        try:
            self.heatingEner = heatingEner[0]
        except:
            self.heatingEner = ["天然气"]
            print("Heating energy input missing, recorded as natural gas")
        self.buildingType = "default"
        self.S = HSTANDARD
        self.standardName,self.standardUnit = self.search_standard()
    
    def read_standard(self):
        functionFlag = False
        s = pd.read_excel(os.path.join(os.path.abspath('.'),"data//heatingdata.xlsx"), 
                                 sheet_name = self.standardName, 
                                 index_col = None)
        if self.standardName == "DB11 T 1413-2017":
            p = self.place.split("_")[0]
            self.standard = s[s["place"] == p]
            functionFlag = True
        else:
            try:
                p = self.place.split("_")[0]
                self.standard = s[s["place"] == p][s["heatingEner"] == self.heatingEner]
            except:
                p = self.place.split("_")[1]
                self.standard = s[s["place"] == p][s["heatingEner"] == self.heatingEner]
        self.standardUnit = self.standard["unit"].values.tolist()[0]
        return functionFlag
    
    def get_data(self,heatingType):
        if heatingType == None:
            heatingType = ["区域集中供暖"]
            print("Heating type missing, recorded as " + heatingType)
        self.data = self.standard[self.standard["heatingType"]==heatingType[0]].iloc[:,4:]
        self.data = self.data.iloc[0]
        return self.data
    
    def get_data_with_function(self,heatingType,func):
        if self.standardName == "DB11 T 1413-2017":
            heatingType = ["default"]
        data = self.standard[self.standard["heatingType"]==heatingType[0]]
        data = data[data["type"] == 
                    func.buildingType][data["subtype1"] == 
                    func.subtype1][data["subtype2"] == 
                    func.subtype2].iloc[:,7:]
        try:
            self.data.append(data.iloc[0])
        except:
            self.data = data.iloc[[0]]
        #return data