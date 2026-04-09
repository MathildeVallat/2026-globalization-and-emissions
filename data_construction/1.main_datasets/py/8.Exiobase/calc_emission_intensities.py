##############################################
#               Exiobase
##############################################



# %% Packages
""" Calculates the hs6 emission intensities from the Exiobase bridge and the Exiobase emission intensity data """
# Insert folder name here
this_folder = "Exiobase"
##########
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())
#%% Prepare and loop
calc_secondary_bridge = False
CPI = statbank.PRIS112()
years = range(1995, 2018+1)
DKK_per_EUR = statbank.exchange_rate(years=[years[0], years[-1]], currency="EUR").fillna(method="bfill") / 100
emsint_measures = ["M_total", "S_total"]
#Prepare all years of exiobase data
xS = pd.concat([pd.read_csv("H:/workdata/706651/Exiobase/exiobase_pxp_" + str(year) + ".csv").assign(AAR=year)[["region", "sector", "x"] + emsint_measures + ["AAR"]] for year in years])
#Adjust units from kg per million euros to tons per 1000 DKK (2015-prices)
for emsint_measure in emsint_measures:
    xS[emsint_measure] = xS[[emsint_measure, "AAR"]].apply(lambda x: x[emsint_measure] * (1/1000) * (1/1000) * (1/DKK_per_EUR[x["AAR"]]) * (CPI[x["AAR"]] / 100), axis=1)
def zeroes_exist(ser):
    if (ser == 0).all():
        return 0
    elif (ser == 0).any():
        return ser.replace(0, np.nan).mean()
    else:
        return ser.mean()

for emsint_measure in emsint_measures:
    xS[emsint_measure + "_mean"] = xS.groupby(["sector", "region"])[emsint_measure].transform(lambda x: zeroes_exist(x))
#Calculate for all years simultaneously
b = sal.load_basic_dataset("Exiobase/hs6_exioprod_bridge_revised_manually.pkl")
hs6_oneforone = b[["hs6", "exio_prod"]].groupby("hs6").size()[b[["hs6", "exio_prod"]].groupby("hs6").size() == 1].index
emsint = pd.Series(np.nan, index=pd.MultiIndex.from_product([xS.AAR.unique(), xS.region.unique(), hs6_oneforone], 
                                                                names=["AAR", "region", "hs6"])).to_frame(name="placeholder").reset_index()
emsint = (emsint.merge(b[["hs6", "exio_prodname"]], on="hs6", how="left")
          .merge(xS, left_on=["AAR", "region", "exio_prodname"], right_on=["AAR", "region", "sector"], how="left")
          .drop(columns=["placeholder"])
          ) 

hs6_oneformore = b[["hs6", "exio_prod"]].groupby("hs6").size()[b[["hs6", "exio_prod"]].groupby("hs6").size() > 1].index
emsint_oneformore = pd.Series(np.nan, index=pd.MultiIndex.from_product([xS.AAR.unique(), xS.region.unique(), hs6_oneformore], 
                                                                    names=["AAR", "region", "hs6"])).to_frame(name="placeholder").reset_index()
for em in emsint_measures:
    emsint_oneformore[em] = list(zip(emsint_oneformore.AAR, emsint_oneformore.region))
    emsint_oneformore[em + "_mean"] = list(zip(emsint_oneformore.AAR, emsint_oneformore.region))
emsint_oneformore.drop(columns=["placeholder"], inplace=True)
#Construct dictionary of correct products
hs_to_prods = {}

hs = emsint_oneformore["hs6"].unique()[0]

def calc_weighted_average(x, emsint_var):
    """calculate weighted average except if values are all zero, then simply return 0 """
    if x[emsint_var].sum() == 0:
        return 0
    elif x["x"].sum() > 0:
        return np.average(x[emsint_var], weights=x["x"])
    else:
        return x[emsint_var].replace(0, np.nan).mean()

def weighted_averages(x, emsint_measure):
    emsint_measures = [emsint_measure, emsint_measure + "_mean"]
    ser = pd.Series(np.nan, index=emsint_measures)
    for em in emsint_measures:
        ser[em] = calc_weighted_average(x, em)
    return ser
   
for hs in emsint_oneformore["hs6"].unique():
    hs_to_prods[hs] = list(b["exio_prodname"][b["hs6"] == hs].values)

hs = emsint_oneformore["hs6"].unique()[0]
for hs in emsint_oneformore["hs6"].unique():
    for emsint_measure in emsint_measures:
        #Calculate emission intensities for the specific hs for each region
        vals = xS.loc[xS.sector.isin(hs_to_prods[hs])].groupby(["AAR", "region"]).apply(weighted_averages, emsint_measure)
        #Insert the region-specific values for this hs
        for em in [emsint_measure, emsint_measure + "_mean"]:
            emsint_oneformore.loc[(emsint_oneformore["hs6"] == hs), em] = emsint_oneformore.loc[(emsint_oneformore["hs6"] == hs), em].map(vals[em])

#Merge the two before exporting
emsint = pd.concat([emsint.drop(columns=["exio_prodname", "sector", "x"]), emsint_oneformore], axis=0, ignore_index=True).sort_values(["hs6"]).reset_index(drop=True).rename(columns={"region":"exio_region"})
emsint = emsint[["AAR", "exio_region", "hs6"] + [em + st for em in emsint_measures for st in ["", "_mean"]]].sort_values(["AAR", "exio_region", "hs6"]).reset_index(drop=True).copy()
#Export
sal.save_final_dataset(emsint, "exio_region_hs6_emsint_allyears.pkl")


#%%
