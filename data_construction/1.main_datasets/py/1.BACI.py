##############################################
#               BACI
##############################################




# %% Packages
"""
The program constructs a polished BACI-data from the original BACI-data source.
"""
# Insert folder name here
this_folder = "BACI"
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())
starttime = datetime.datetime.now() #takes about 25m to run

# Parameters
hs_digits = 6
years = range(1995, 2018+1)
# For deflating the nominal quantities (into 2015 prices)
CPI = statbank.PRIS112()
# Load exchange-rates for converting BACI data, originally in dollars to DKK
US_DK_ExchangeRate = statbank.exchange_rate(currency="USD")

# %% Load HS6 to NACE4 key:
HS6_NACE4 = pd.read_stata("I:/Workdata/706651/data/CEPII/BACI/hs6_cpa4.dta")
HS6_NACE4["hs6"] = HS6_NACE4["hs6"].astype(int).astype(str)
HS6_NACE4["cpa4"] = HS6_NACE4["cpa4"].astype(str)
HS6_NACE4 = HS6_NACE4.rename(columns={"cpa4":"NACE4"})
HS6_NACE4.loc[HS6_NACE4["hs6"].str.len() == 5, "hs6"] = "0" + HS6_NACE4.loc[HS6_NACE4["hs6"].str.len() == 5, "hs6"]
HS6_NACE4.loc[HS6_NACE4["NACE4"].str.len() == 3, "NACE4"] = "0" + HS6_NACE4.loc[HS6_NACE4["NACE4"].str.len() == 3, "NACE4"]

# %% Load COMTRADE data (BACI)
BACI = pd.DataFrame(columns=["AAR", "hs" + str(hs_digits), "shift", "origin", "country_o", "destination", "country_d", "NACE4"])
for year in years:
    print("Year: " + str(year) + ".")
    #Load
    dtypes = {"year":float, "hs6":str, "value":float, "iso2_o":str, "iso2_d":str, "country_d":str, "country_o":str}   
    df = pd.read_csv("I:/Workdata/706651/data/CEPII/BACI/" + "baci92_" + str(year) + ".csv", usecols=list(dtypes.keys()), dtype=dtypes)
    #Hard-coded data-additions:
    if "OP" not in df[["iso2_d", "iso2_o"]].stack().unique() and "Occupied Palestinian Territory" in df[["country_d", "country_o"]].stack().unique():
        print("Inserting OP in iso2_d and iso2_o for NaN (Occupied Palestinian Territory)")
        df.loc[df.country_d == "Occupied Palestinian Territory", "iso2_d"] = "OP"
        df.loc[df.country_o == "Occupied Palestinian Territory", "iso2_o"] = "OP"
        
    if "BE" not in df[["iso2_d", "iso2_o"]].stack().unique() and "Belgium-Luxembourg" in df[["country_d", "country_o"]].stack().unique(): 
        print("Inserting BE in iso2_d and iso2_o for NaN (Belgium-Luxembourg)")
        df.loc[df.country_d == "Belgium-Luxembourg", "iso2_d"] = "BE"
        df.loc[df.country_o == "Belgium-Luxembourg", "iso2_o"] = "BE"
    else:
        raise Exception("Cannot insert BE for Belgium")

    if "EF" not in df[["iso2_d", "iso2_o"]].stack().unique() and "Europ_EFTA_Nes" in df[["country_d", "country_o"]].stack().unique():
        print("Inserting EF in iso2_d and iso2_o for NaN (Europ_EFTA_Nes)")
        df.loc[df.country_d == "Europ_EFTA_Nes", "iso2_d"] = "EF"
        df.loc[df.country_o == "Europ_EFTA_Nes", "iso2_o"] = "EF"
    #Rename
    df.rename({"year":"AAR", "value":"shift", "iso2_o":"origin", "iso2_d":"destination"}, axis="columns", inplace=True)
    #Deflate values
    df["shift"] = df["shift"] / (CPI[year] / 100)
    # Change values from US-dollars to DKK
    df["shift"] = df["shift"] * (US_DK_ExchangeRate[year]/100)
    #Some product codes have 5 digits, so we assume they need a zero in front (because they started numeric in SAS)
    df.loc[df["hs6"].apply(len) == 5, "hs6"] = "0" + df.loc[df["hs6"].apply(len) == 5, "hs6"]
    assert df["hs6"].apply(len).unique()[0] == 6, "Some product codes don't have 6 digits"
    assert len(df.AAR.unique()) == 1 and df.AAR.unique()[0] == year, "More than 1 year"
    # Merge NACE4 codes on:
    df = df.merge(HS6_NACE4, how="left", on="hs6")
    #Hs6 codes could be restricted to be hs4 for example here
    df["hs" + str(hs_digits)] = df["hs6"].apply(lambda x: x[0:hs_digits])
    #Check for NaNs
    assert df.loc[:, ["destination", "origin", "hs" + str(hs_digits), "shift"]].isna().sum().sum() == 0, "NaNs in important variables"
    #Save BACI
    BACI = pd.concat([BACI, df]).reset_index(drop=True)

# %% Save BACI
sal.save_final_dataset(BACI[["AAR", "hs6", "shift", "origin", "destination", "NACE4", "country_o", "country_d"]], "BACI.pkl")
print(datetime.datetime.now() - starttime)

