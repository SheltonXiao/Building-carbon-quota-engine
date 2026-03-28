# -*- coding: utf-8 -*-
"""
Created on Mon Jan 24 14:17:25 2022

@author: Tong
"""

#import pandas as pd
from scripts.dataLoader import data_loader#,carbon_factor_loader
#from scripts.reportGeneration import generate_report
from scripts.dataReadFromDB import carbon_factor_reader_fromDB,write_record_toDB
#import json

def main(jsonPath = "input/recordnew.json"):
    calculations = data_loader(jsonPath)#data_loader("input/input_template2.json")#data_loader("input/recordnew.json")
    
    for calculation in calculations:
        if calculation.user_config == 0:
            continue
        carbonFactor = carbon_factor_reader_fromDB(calculation.building)
        #carbonFactor = carbon_factor_loader("input/carbon_factor.json")
        calculation.start_calculation(carbonFactor)
        
        calculation.check_and_modify()
        
        write_record_toDB(calculation)
        
    return calculations

if __name__ == "__main__":
    calculations = main("input/calculation.json")
    
    """
    generate_report(building)
    """