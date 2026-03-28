# -*- coding: utf-8 -*-
"""
Created on Mon Jan 24 14:34:04 2022

# All standards follow consistent data and modification
@author: Tong
"""

OFFICE_T0 = 2500
OFFICE_S0 = 10
HOTEL_H0 = 0.5
HOTEL_R0 = 0.7
MARKET_T0 = {
    "超市":5500,
    "购物中心":4570,
    "百货店":4570,
    "一般商铺":5000
    }

def office_modification(T = OFFICE_T0, S = OFFICE_S0):
    T = T if T else OFFICE_T0
    S = S if S else OFFICE_S0
    gamma1 = 0.3 + OFFICE_T0/T * 0.7
    gamma2 = 0.7 + S/OFFICE_S0 * 0.3
    return gamma1*gamma2

def hotel_modification(H = HOTEL_H0, R = HOTEL_R0):
    H = H if H else HOTEL_H0
    R = R if R else HOTEL_R0
    theta1 = 0.4 + HOTEL_H0/H * 0.6
    theta2 = 0.5 + R/HOTEL_R0 * 0.5
    return theta1*theta2

def market_modification(T = MARKET_T0["超市"], subtype2 = "超市"):
    T0 = MARKET_T0[subtype2]
    T = T if T else T0
    delta = 0.3 + T0/T * 0.7
    return delta

