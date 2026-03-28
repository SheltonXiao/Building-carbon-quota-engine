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

def main(jsonPath = "input/calculation.json"):
    calculations = data_loader(jsonPath)#data_loader("input/input_template2.json")#data_loader("input/recordnew.json")
    
    for calculation in calculations:
        if calculation.choice == 0:
            continue
        carbonFactor = carbon_factor_reader_fromDB(calculation.building)
        #carbonFactor = carbon_factor_loader("input/carbon_factor.json")
        calculation.start_calculation(carbonFactor)
        
        calculation.check_and_modify()
        
        try:
            write_record_toDB(calculation)
        except:
            pass
        
    return calculations

if __name__ == "__main__":
    try:
        calculations = main("input/calculation.json")
        result = ""
        for cal in calculations:
            if len(result) > 0:
                result += "-"
            if cal.choice == 0:
                result += "USER DEFINE"
            elif cal.building.carbonlimit['约束值'] > 0:
                result += "%.2d"%(cal.building.carbonlimit['约束值']*cal.building.area.sum())
            else:
                result += "NO HISTORY DATA"
        #print('pythonResponse-result:'+result)
        
        heat,cool,other = "","",""
        for cal in calculations:
            if len(result) > 0:
                heat += "-"
                cool += "-"
                other += "-"
            if cal.choice == 0:
                heat += "USER DEFINE"
                cool += "USER DEFINE"
                other += "USER DEFINE"
            elif cal.building.carbonlimit['约束值'] > 0:
                try:
                    heat = "%.2d"%(cal.building.heatingenergylimit['约束值']*cal.building.area.sum())
                    cool = "%.2d"%(cal.building.coolingenergylimit['约束值']*cal.building.area.sum())
                    other = "%.2d"%(cal.building.otherenergylimit['约束值']*cal.building.area.sum())
                except:
                    heat,cool,other = -9999,-9999,-9999 #cannot convert float NaN to integer
            else:
                heat += "NO HISTORY DATA"
                cool += "NO HISTORY DATA"
                other += "NO HISTORY DATA"
        re = ",".join([result,heat,cool,other])
        print('pythonResponse-result:'+re)
        
    except:
        print('pythonResponse-result:ERROR')
    
    """
    generate_report(building)
    """