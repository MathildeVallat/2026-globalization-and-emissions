##############################################
#             EU ETS and PRTR
##############################################


"""
This code loads the rawdata for EU ETS and PRTR.
"""
##############################################################################

# %%
# Insert folder name here
this_folder = "PRTR_EUETS"
##########
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())

#STATS object
pd.set_option("max_colwidth", 800) #Show more of each column in df
STATS = sal.initialize_STATS()

list_of_textables = []


# %% Section 1 - Load Emission data (PRTR and EUETS)
PATHS = ['H:/rawdata/706651/Eksterndata/Miljødata/activity_codes.sas7bdat',
         'H:/rawdata/706651/Eksterndata/Miljødata/air1_export.sas7bdat',
         'H:/rawdata/706651/Eksterndata/Miljødata/air2_export.sas7bdat',
         'H:/rawdata/706651/Eksterndata/Miljødata/euets_export.sas7bdat']

#PRTR AND EUETS
DATA = []
for path in PATHS:
    DATA.append(pd.read_sas(path, encoding="iso-8859-1"))


# %% No Short pollutant names on AIR2 - create key using AIR1 and merge
KEY = DATA[1][["Pollutant_ID", "Pollutant_Short"]].drop_duplicates()
Pollutants = KEY["Pollutant_Short"].tolist()
DATA[2] = pd.merge(DATA[2], KEY, on="Pollutant_ID", how="left")

del KEY

#%% Prepare AIR1 and AIR2
keep = ["CVRPnr", "CVRnr", "Aar", "Udledning", "Pollutant_Short"]
for i in [1, 2]:
    DATA[i] = DATA[i][keep]
    DATA[i] = DATA[i].pivot_table(index=["CVRPnr", "CVRnr", "Aar"], values="Udledning", columns="Pollutant_Short")
    DATA[i] = DATA[i].reset_index(level=["CVRPnr", "CVRnr", "Aar"])
    DATA[i].columns.name = None #Removes "Pollutant_Short" as column index name
    DATA[i]["Source"] = "AIR" + str(i)

# %% Create PRTR by combining AIR1 and AIR2
PRTR = pd.concat([DATA[1], DATA[2]])

# Remove completely duplicated rows (ignore Source column before checking for duplicates)
PRTR = PRTR.drop_duplicates(subset=PRTR.columns.difference(["Source"])).sort_values(["CVRPnr", "CVRnr", "Aar"]).reset_index(drop=True)

#If multiple entries with the same CVR-P-Y exist, take the mean of the values (ignores nan)
#This also drops the column "Source" automatically since it is not numeric and so mean() is not defined
PRTR = PRTR.groupby(["CVRPnr", "CVRnr", "Aar"]).mean().reset_index()


# %% Rename column names
PRTR.rename(columns={"CVRnr": "JURNR", "CVRPnr": "PNR", "Aar": "AAR", "CO2": "CO2_PRTR", "NOX": "NOX_PRTR"}, inplace=True) 
PRTR["JURNR"] = pd.to_numeric(PRTR["JURNR"], errors="raise")

# %% Remove observations with year == 2002 or 2003.
# We are only supposed to have to PRTR for 2001, 2004, 2007 and onwards.
PRTR = PRTR[(PRTR.AAR != 2002) & (PRTR.AAR != 2003) & (PRTR.AAR != 2005) & (PRTR.AAR != 2006)]

# %% Aggregate data to CVR-level as our other data sources are on this level 
PRTR = PRTR.sort_values(["JURNR", "PNR", "AAR"]).reset_index(drop=True)

#Count the number of unique PNRs (total and on average in a year)
STATS = sal.add_row_to_STATS(STATS, ["Unique PNRs in PRTR after cleaning, total across all years, ems>0", len(PRTR.PNR.unique())])
STATS = sal.add_row_to_STATS(STATS, ["clean PRTR, Unique PNRs, average 2007-2014, ems>0", \
                                np.mean(PRTR[(PRTR.CO2_PRTR > 0) & (PRTR.AAR.between(2007, 2014, inclusive=True))].groupby("AAR")["PNR"].nunique()), \
                                "280"])
STATS = sal.add_row_to_STATS(STATS, ["clean PRTR, Unique PNRs, average 2001 + 2015-2018, ems>0", \
                                np.mean(PRTR[(PRTR.CO2_PRTR > 0) & ((PRTR.AAR < 2007) | (PRTR.AAR > 2014))].groupby("AAR")["PNR"].nunique())])

#%% Aggregate to firm-level

#Here we use sum, so that emissions from each plant inside a firm are added
PRTR = PRTR.groupby(["JURNR", "AAR"], as_index=False).sum()

#%% Add stats
STATS = sal.add_row_to_STATS(STATS, ["clean PRTR, Unique CVRs, average 2007-2014, ems>0", \
                                np.mean(PRTR[(PRTR.CO2_PRTR > 0) & (PRTR.AAR.between(2007, 2014, inclusive=True))].groupby("AAR")["JURNR"].nunique())])
STATS = sal.add_row_to_STATS(STATS, ["clean PRTR, Unique CVRs, average 2001 + 2015-2018, ems>0", \
                                np.mean(PRTR[(PRTR.CO2_PRTR > 0) & ((PRTR.AAR < 2007) | (PRTR.AAR > 2014))].groupby("AAR")["JURNR"].nunique())])

STATS = sal.add_row_to_STATS(STATS, ["clean PRTR, average yearly CO2 in mil. tons, 2001-2007", \
                                              round(np.mean(PRTR[PRTR.AAR <= 2007].groupby("AAR")["CO2_PRTR"].sum()/1_000_000), 2)])

STATS = sal.add_row_to_STATS(STATS, ["clean PRTR, average yearly CO2 in mil. tons, 2014", \
                                              round(np.mean(PRTR[PRTR.AAR == 2014]["CO2_PRTR"].sum()/1_000_000), 2)])


# %% ########################################
# ############ Prepare EUETS - DATA[3]

EUETS = DATA[3].copy()

# %% Rename and change data type and remove rows with nan CVR
EUETS.rename(columns={"CVR":"JURNR", "Year":"AAR", "P_nr":"PNR", "VERIFIED_EMISSIONS": "CO2_ETS", "ALLOCATION": "Allocation_ETS"}, inplace=True)
EUETS["JURNR"] = pd.to_numeric(EUETS["JURNR"], errors="raise")

print("We lose approximately " + str(round(EUETS[EUETS.JURNR.isna()].CO2_ETS.sum()/1000, 0)) + \
    " thousand tons of CO2 emissions \nin total across all years from dropping missing CVRs.\n")

EUETS = EUETS.loc[~(EUETS["JURNR"].isnull())]

print("After dropping observations with missing CVRs, there are still\n" + str(len(EUETS[EUETS.PNR.isna()])) + " missing PNRs " + \
    "across " + str(len(EUETS[EUETS.PNR.isna()].JURNR.unique())) + " unique CVRs.")

# %% Observations with -1 and -2 in "CO2_ETS" are changed to np.nan as they are reported to be "blank" - often due to the plant closing.
EUETS.loc[EUETS[EUETS["CO2_ETS"] < 0].index, "CO2_ETS"] = np.nan

# %% If one PNR belongs to multiple CVRs in a single year, delete all observations or keep one if that is the only one with positive emissions.
UNIQ_PNR = EUETS.drop_duplicates(subset=["JURNR", "PNR"], keep="first")
UNIQ_PNR = UNIQ_PNR[UNIQ_PNR.duplicated(subset=["PNR"], keep=False)]
UNIQ_PNR = UNIQ_PNR[~UNIQ_PNR.PNR.isna()]
for pnr in UNIQ_PNR.PNR.unique():
    df_pnr = UNIQ_PNR[UNIQ_PNR.PNR == pnr]
    if (df_pnr.CO2_ETS > 0).sum() == 1:
        #Delete rows from EUETS accordingly
        print("Deletes " + str(len(df_pnr[~(df_pnr.CO2_ETS > 0)])) + " row(s) due to the PNR-number " + str(pnr) + " having \n multiple CVRs. " + \
              "Deleted the ones with non-positive emissions.")
        EUETS.drop(df_pnr[~(df_pnr.CO2_ETS > 0)].index, axis=0, inplace=True)

# %% Drop some columns and group on CVR-YEAR (sum over PNR, which we drop), also add to stats
drop_cols = [col for col in EUETS.columns if col not in ['JURNR', 'PNR', 'AAR', 'CO2_ETS', 'Allocation_ETS']]
EUETS.drop(columns=drop_cols, inplace=True)

STATS = sal.add_row_to_STATS(STATS, ["clean EUETS, unique PNRs, avg. 2005-2018", np.mean(EUETS[EUETS.CO2_ETS > 0].groupby("AAR")["PNR"].nunique())])

#%% Aggregate to firm level and add to stats
EUETS = EUETS.groupby(["JURNR", "AAR"], as_index=False).sum()
EUETS["JURNR"] = pd.to_numeric(EUETS["JURNR"], errors="raise")

assert EUETS["JURNR"].isnull().sum() == 0, "nans in JURNRs"

STATS = sal.add_row_to_STATS(STATS, ["clean EUETS, unique CVRs, avg. 2005-2018", np.mean(EUETS[EUETS.CO2_ETS > 0].groupby("AAR")["JURNR"].nunique()), 200])

STATS = sal.add_row_to_STATS(STATS, ["EUETS, total CO2, 2005-2007, million t", \
                                np.mean(EUETS[EUETS.AAR.between(2005, 2007)].groupby("AAR")["CO2_ETS"].sum())/1_000_000])

STATS = sal.add_row_to_STATS(STATS, ["EUETS, total CO2, 2018, million t", \
                                np.mean(EUETS[(EUETS.AAR == 2018)].groupby("AAR")["CO2_ETS"].sum())/1_000_000])


PRTR_EUETS = pd.merge(PRTR, EUETS, how="outer", on=["JURNR", "AAR"]).rename(columns={"JURNR":"CVRNR"})

list_of_textables.append(pytex.TexTable(STATS, caption="Stats for create firm environment"))

sal.save_final_dataset(PRTR_EUETS, "PRTR_EUETS.pkl")
#%%