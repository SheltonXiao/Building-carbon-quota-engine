# -*- coding: utf-8 -*-
"""
Created on Wed Feb 23 15:45:21 2022
Read necessary information from the database
Write information to the database
@author: Tong
"""
import pandas as pd

import pymysql
#import mysql.connector

import time
import datetime

import sys
import os
sys.path.append(os.path.abspath('..'))
from standard.utils.unitConversion import carbon_unit_conversion

UNIT = {"电":"kgCO2/kWh",
        "天然气":"kgCO2/Nm3",
        "热水":"tCO2/GJ"}

config = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", ""),
    "port": int(os.environ.get("DB_PORT", 3306)),
    "database": os.environ.get("DB_NAME", "database_name"),
}

def carbon_factor_reader_fromDB(building):

    sql = "SELECT * FROM BUILDING_CARBON_FACTOR WHERE BUILDING_ID = "\
                + str(building.buildingID)
                
    col = ["ID","Building_ID", "Carbon_factor", "Start_time", "End_time",
           "Operate_time", "Factor_type","Get_way"]
    
    results = _sql_connector([sql], get=True)
                
    if results is not None:
        carbonFactor = pd.DataFrame(results, columns = col)
        carbonFactor = carbonFactor.set_index(["ID"])
        carbonFactor["Factor_type"] = carbonFactor["Factor_type"].replace(
                 {"1":"电","3":"天然气","5":"热水"})
                
        carbonFactor["unit"] = carbonFactor["Factor_type"].apply(lambda x: UNIT[x])
        carbonFactor["convert"] = carbonFactor["unit"].apply(lambda x: carbon_unit_conversion(x))
                
        startT = [each.year for each in carbonFactor["Start_time"]]
        startInd = [each <= building.year for each in startT]
        carbonFactor = carbonFactor[startInd]
        
        carbonFactor = carbonFactor[carbonFactor["Start_time"] < 
                                    datetime.datetime.now()]
        
        endInd = []
        for each in carbonFactor["End_time"]:
            try:
                _ = each < datetime.datetime.now()
                endInd.append(not _)
            except: # In case of NoneType in the database
                endInd.append(True)
                
        #endT = [each.year for each in carbonFactor["End_time"]]
        #endInd = [each >= building.year for each in endT]
        carbonFactor = carbonFactor[endInd]
                
        carbonFactor["Carbon_factor"] = carbonFactor["Carbon_factor"]*carbonFactor["convert"]
                
        carbonFactordf = carbonFactor[["Carbon_factor"]]
        carbonFactordf.index = carbonFactor["Factor_type"]
        return carbonFactordf
    else:
        return None
   
def write_record_toDB(calculation):

    building = calculation.building
    
    base = building.carbonlimit['约束值']
    if base > 0:
        emCap = building.carbonlimit['约束值']*building.area.sum()
    else:
        emCap = base
    try:
        heat = building.heatingenergylimit['约束值']*building.area.sum()
        cool = building.coolingenergylimit['约束值']*building.area.sum()
        other = building.otherenergylimit['约束值']*building.area.sum()
    except:
        heat,cool,other = -9999,-9999,-9999 #cannot convert float NaN to integer
    
    sql = "INSERT INTO BUILDING_YEAR_PARAM(BUILDING_ID,\
        YEAR,EMISSION_CAPACITY,INTENSITY_BASELINE,\
        SOURCE,\
        HEATING_CAPACITY_KWH,\
        COOLING_CAPACITY_KWH,\
        OTHER_CAPACITY_KWH) VALUES ('%s', '%s', '%d', '%d', '%s',\
                                    '%.2f', '%.2f', '%.2f');" % \
        (building.buildingID, building.year, emCap, base, 
         calculation.calculationInfo,
         heat,
         cool,
         other)
    
    sql2 = "UPDATE BUILDING_YEAR_PARAM\
        SET EMISSION_CAPACITY = '%d',\
        INTENSITY_BASELINE = '%d',\
        SOURCE = '%s',\
        WHERE BUILDING_ID = '%s' &&  YEAR = '%s';" % \
        (emCap, base, calculation.calculationInfo,
         building.buildingID, building.year)
        
    sql3 = "DELETE FROM BUILDING_YEAR_PARAM\
        WHERE BUILDING_ID = '%s' AND \
        YEAR = '%s';"% \
        (building.buildingID, building.year)
    
    if calculation.FORMER:
        _sql_connector([sql3,sql])
    else:
        _ = _sql_connector([sql])
        if _ is None:
            print("Retrying")
            _sql_connector([sql3,sql])
    
def search_record_fromDB(building):
    
    sql = "SELECT * FROM BUILDING_YEAR_PARAM WHERE \
        BUILDING_ID = '%s' AND YEAR = '%s'" % (
        building.buildingID, building.year)
    
    col = ["Building_ID", "Year", "Emission_capacity", "Intensity_baseline",
           "Operate_time", "Source"]
    
    results = _sql_connector([sql], get=True)
    
    if results is not None:
        if len(results) > 0:
            collen = len(results[0])
            col = col + list(range(collen - len(col)))
            carbon = pd.DataFrame(results, columns = col)
            carbon = carbon[["Building_ID", "Year", "Intensity_baseline", "Operate_time"]]
            return carbon
        else:
            return None
    else:
        return None
    
def read_former_record_fromDB(building):
    
    sql = "SELECT * FROM BUILDING_YEAR_CARBON WHERE \
        BUILDING_ID = '%s' AND YEAR = '%s'" % (
        building.buildingID, building.year)
    
    col = ["Building_ID", "Year", "Carbon_total", 
           "Operate_time"]
    
    results = _sql_connector([sql], get=True)
    
    if results is not None:
        carbonHis = pd.DataFrame(results, columns = col)
        if len(carbonHis) > 0:
            return carbonHis
        else:
            return None
    else:
        return None

def read_history_record_fromDB(building):
    db = pymysql.connect(**config)
    cursor = db.cursor()
    
    sql = "SELECT * FROM BUILDING_YEAR_CARBON WHERE \
        BUILDING_ID = '%s'" % (
        building.buildingID)
    
    col = ["Building_ID", "Year", "Carbon_total", 
           "Operate_time"]
    
    try:
        # Execute SQL query
        cursor.execute(sql)
        # Fetch all records
        results = cursor.fetchall()
        db.close()
        carbonHis = pd.DataFrame(results, columns = col)
        carbonHis = carbonHis[carbonHis["Year"] < building.year]
        if len(carbonHis) > 0:
            return carbonHis
        else:
            return None
    except:
        print ("Error: unable to fetch data")
        db.close()
        return None

def _sql_connector(sqlLis, get = False, connectNum = 10, 
                  executeNum = 3, sleepTime = 3):
    n =0
    while n < connectNum:
        n += 1
        try:
            db = pymysql.connect(**config)
            #db = mysql.connector.connect(**config)
            
            cursor = db.cursor()
                
            try:
                for sql in sqlLis:
                    # Execute SQL query
                    cursor.execute(sql)
                if get:
                    # Fetch all records
                    results = cursor.fetchall()
                    db.close()
                    return results
                else:
                    # Commit to database
                    db.commit()
                    db.close()
                    return []
            except:
                if not get:
                    db.rollback()
                db.close()
                if n >= executeNum:
                    info = "Error: unable to fetch data" if get else "Warning: unable to insert data"
                    print (info)
                    return None
        except:
            # Only catch database connection failures
            time.sleep(sleepTime)