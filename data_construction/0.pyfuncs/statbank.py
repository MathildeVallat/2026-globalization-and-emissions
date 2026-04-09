#########################
#   PYTHON FUNCTIONS
#########################



""" This module collects a series of functions used for loading data from .xlsx-files from 
    the statbank of Statistics Denmark. These files must be saved in the input-folder of the cwd """


import os
import re
from datetime import datetime
from dateutil.relativedelta import relativedelta
import warnings
import numpy as np
import pandas as pd

def get_statbank_path():
    return "I:/Workdata/706651/Projects/TradeAndEmissions/Data/datasets/statbank_input_data/"

def getNumbers(code):
    """ Extract NR117 number from the (number-name) row """
    val = re.findall(r'[0-9]+', code)
    if len(val) == 1:
        NACEcode = int(val[0][:2])
    else:
        NACEcode = 0    
    return NACEcode

def NR117_to_NACE2(df, code):
    """ Aggregates NR117 to NACE2. The two first digits of NR117 are NACE2 """

    df[str(code)] = df[str(code)].apply(lambda x: getNumbers(x))
    # Remove non NACE2 categories
    df = df[df[str(code)] != 0]
    # Aggregate from 117-NR-level to NACE2-digit
    df = df.groupby([str(code)], as_index=False).sum() # 
    return df  


def MRU1_CO2_ex_biomass():

    """ Fetches CO2 emissions from the StatBank file MRU1_CO1_ex_biomass.xlsx """
    #Looks for file in input-folder:
    df = pd.read_excel(get_statbank_path() + "MRU1_CO2_ex_biomass.xlsx", skiprows=2)
    
    df.drop("Unnamed: 0", axis="columns", inplace=True)
    df.rename(columns={"Unnamed: 1": "NACE2"}, inplace=True)
    
    #Convert sector codes
    df = NR117_to_NACE2(df, "NACE2")

    #Rearrange to have two columns: year and CO2 StatBank 
    df = pd.melt(df, id_vars="NACE2", value_vars=df.columns[1:].tolist(), var_name="AAR", value_name="CO2 StatBank")

    #Numeric years
    df["AAR"] = df["AAR"].astype(int)

    #Units in tonnes
    df["CO2 StatBank"] = df["CO2 StatBank"] * 1000
    

    return df

def IPOP2015(baseyear=2005):
    """ Fetches the prodution index for danish manufacturing, seasonally adjusted. 2000-2020"""
    
    df = pd.read_excel(get_statbank_path() + "IPOP2015.xlsx", skiprows=2)
    
    df.drop(["Unnamed: 0", "Unnamed: 1"], axis="columns", inplace=True)

    df = pd.melt(df, var_name="AARMONTH", value_name="ProductionIdx")

    #A yearly observation is the monthly observation from december, rest is dropped
    df = df[df["AARMONTH"].apply(lambda x: float(x[5:])) == 12].reset_index(drop=True)
    df["AARMONTH"] = df["AARMONTH"].apply(lambda x: int(x[0:4]))
    df.rename({"AARMONTH":"AAR"}, axis="columns", inplace=True)

    baseyear_idx = (df["AAR"] == baseyear).to_numpy().nonzero()[0][0]
    df["ProductionIdx"] = df["ProductionIdx"]/df.loc[baseyear_idx, "ProductionIdx"] * 100

    df = df.loc[baseyear_idx:, :]

    return df

def PROD01X(baseyear=2005):
    """ Fetches the prodution index for danish manufacturing, seasonally adjusted. 1985-2008"""

    df = pd.read_excel(get_statbank_path() + "PROD01X.xlsx", skiprows=2)
    df.drop(["Unnamed: 0", "Unnamed: 1"], axis="columns", inplace=True)

    df = pd.melt(df, var_name="AARMONTH", value_name="ProductionIdx")

    #A yearly observation is the monthly observation from december, rest is dropped
    df = df[df["AARMONTH"].apply(lambda x: float(x[5:])) == 12].reset_index(drop=True)
    df["AARMONTH"] = df["AARMONTH"].apply(lambda x: int(x[0:4]))
    df.rename({"AARMONTH":"AAR"}, axis="columns", inplace=True)

    #Baseyear = 2005, ultimo january
    baseyear_idx = (df["AAR"] == baseyear).to_numpy().nonzero()[0][0]
    df["ProductionIdx"] = df["ProductionIdx"]/df.loc[baseyear_idx, "ProductionIdx"] * 100
    df = df.loc[0:baseyear_idx, :]

    return df
    
def PRIS112(years=None):
    """ Fetches the CPI from the excel file "PRIS112" from the input folder, chooses the years between the two year supplied and returns a series 
    where the index is the year and the value is the CPI. The baseline year is currently 2005. """

    if years is None:
        years = [1995, 2020]
    else:
        assert len(years) == 2, "years is not of length 2"

    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=PendingDeprecationWarning)
        warnings.filterwarnings("ignore", category=DeprecationWarning)
        df = pd.read_excel(get_statbank_path() + "PRIS112.xlsx", skiprows=2).drop(columns=["Unnamed: 0"]).transpose().rename({0:"CPI"}, axis="columns")

    df.index = pd.to_numeric(df.index, errors="raise")
    ser = df.loc[years[0]:years[1], "CPI"]

    return ser


def exchange_rate(years=None, currency="USD"):
    """ Fetches the US-DK-Exchange from the excel file "DNVALA" from the input folder, chooses the years between the two year supplied and returns a series 
    where the index is the year and the value is the amount of DKK per 100 dollars. """

    if years is None:
        years = [1990, 2020]
    else:
        assert len(years) == 2, "years is not of length 2"

    df = (
        pd.read_excel(get_statbank_path() + "DNVALA_2.xlsx", skiprows=2)
        .drop(columns=["Unnamed: 0", "Unnamed: 1"])
        .set_index("Unnamed: 2")
        .transpose()
        .rename(columns={"Euro  (Jan. 1999-)":"EUR_DKK_ExchangeRate", "Amerikanske dollar  (Jan. 1979-)":"US_DK_ExchangeRate"})
        .replace("..", np.nan)
    )
    df.columns.name = None
    df.index = pd.to_numeric(df.index, errors="raise")

    #Restrict years
    df = df.loc[years[0]:years[1], :]
    if currency == "USD":
        return df["US_DK_ExchangeRate"]
    elif currency == "EUR":
        return df["EUR_DKK_ExchangeRate"]
    else:
        print("Currency: " + currency + " cannot be chosen. Returning NaN.")
        return np.nan

def DRIVHUS2(biomass):
    assert biomass in ["added", "without", "only"]
    df = (
        pd.read_excel(get_statbank_path() + "/DRIVHUS2.xlsx", skiprows=2, skipfooter=2)
        .rename(columns={"Unnamed: 1":"CO2_category", "Unnamed: 2":"NR117"})
        .drop(columns=["Unnamed: 0"])
    )

    #fill the column called CO2_category with the correct values
    idx1 = df.loc[df["CO2_category"] == "Kuldioxid (CO2) fra afbrænding af biomasse", "CO2_category"].index[0]
    idx2 = df.loc[df["CO2_category"] == "Kuldioxid (CO2), ekskl. fra afbrænding af biomasse", "CO2_category"].index[0]

    df.loc[idx1:idx2, "CO2_category"] = "Kuldioxid (CO2) fra afbrænding af biomasse"
    df.loc[idx2:, "CO2_category"] = "Kuldioxid (CO2), ekskl. fra afbrænding af biomasse"

    #Clean the industry column, restrict to manufacturing

    df = df[df["NR117"].str.match("^[0-9]+")].copy()

    #Take only the sector number, discard the name
    df["NR117"] = df["NR117"].str.split(" ", n=1, expand=True)[0]

    #Pick industries above 06 and below 33 (NACE2), this means industrial sector and natural resource extraction
    rows = df["NR117"].apply(lambda x: True if ((float(x[0:2]) >= 6) and (float(x[0:2]) <= 33)) else False)
    df = df[rows].reset_index(drop=True)

    if biomass == "added":
        df = df.loc[df["CO2_category"].isin(["Kuldioxid (CO2) fra afbrænding af biomasse", "Kuldioxid (CO2), ekskl. fra afbrænding af biomasse"]), :]
    elif biomass == "without":
        df = df.loc[df["CO2_category"].isin(["Kuldioxid (CO2), ekskl. fra afbrænding af biomasse"])]
    else:
        raise Exception("Can only do biomass = added or without at the moment. Edit code in statbank module.")

    df = df.drop(columns="CO2_category").groupby("NR117").sum()
    #Adjust units from 1000 tons to tons
    df = df.reset_index()
    return df

def MRU1_CO2_incl_biomass():

    """ Fetches CO2 emissions from the StatBank file MRU1_CO1_ex_biomass.xlsx """
    #Looks for file in input-folder:
    df = pd.read_excel(get_statbank_path() + "MRU1_CO2_incl_biomass.xlsx", skiprows=2)
    
    df.drop("Unnamed: 0", axis="columns", inplace=True)
    df.rename(columns={"Unnamed: 1": "NACE2"}, inplace=True)
    
    #Convert sector codes
    df = NR117_to_NACE2(df, "NACE2")

    #Rearrange to have two columns: year and CO2 StatBank 
    df = pd.melt(df, id_vars="NACE2", value_vars=df.columns[1:].tolist(), var_name="AAR", value_name="CO2 StatBank")

    #Numeric years
    df["AAR"] = df["AAR"].astype(int)

    #Units in tonnes
    df["CO2 StatBank"] = df["CO2 StatBank"] * 1000

    return df

