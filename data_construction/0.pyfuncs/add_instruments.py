
#########################
#   PYTHON FUNCTIONS
#########################

"""
Calculate instruments object, which takes a CVRNR and an entry year (of that firm) and 
returns the instrument values for that firm in the years for which it is possible (all years must lie after the entry year).
"""

# %%
# Insert folder name here
this_folder = "Sample_selection"
##########
import os
user = {"FIWY6651":"Jonathan", "FFYF6651":"August"}.get(os.getlogin())
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/Offshoring/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())
warnings.filterwarnings("error")

#%%
def find_entry_year(CVRNR, df):
    assert "AAR" in df.columns
    assert "CVRNR" in df.columns
    return df.loc[df.CVRNR == CVRNR, "AAR"].min()

def construct_column_name(year, prefix, double, hs_level):
    name = prefix + "_" + str(int(year))
    if double:
        name += "_" + str(int(year) - 1)
    if hs_level is not None:
        name += "hs" + str(hs_level)
    return name 

def find_instrument_prefix(instruments):
    prefix = list(set([c.split("_")[0] for c in instruments.columns if c not in ["AAR", "CVRNR"]]))
    assert len(prefix) == 1
    return prefix[0]


def find_feasible_WES(CVRNR, entry_year, instruments, instrument_prefix, double=True, hs_level=6):
    assert isinstance(entry_year, float)
    assert isinstance(CVRNR, float)
    assert isinstance(instruments, pd.DataFrame)
    if CVRNR in instruments.CVRNR.values:
        instruments_firm = instruments.loc[(instruments.CVRNR == CVRNR)]

        #If no rows exist in the entry year or later, simply return none, since that means we cannot fetch any WES for this firm        
        if len(instruments_firm.loc[(instruments_firm.AAR >= entry_year)]) == 0:
            return None
        
        year = entry_year
        while year <= 2018:  #entry not possible after 2012. Fix in shares code. 
            WES_col = construct_column_name(year - 1, instrument_prefix, double, hs_level)
            if WES_col in instruments_firm.columns:
                #Check if a value for the instrument exists in year + 1
                if len(instruments_firm.loc[instruments_firm.AAR == year]) > 0:
                    if not pd.isna(instruments_firm.loc[(instruments_firm.AAR == year), WES_col].values[0]):
                        #If a value exists, use that and the following ones, replacing nans with zeros
                        return instruments_firm.loc[instruments_firm.AAR >= year, ["AAR", "CVRNR", WES_col]].fillna(0).reset_index(drop=True)
                    else:
                        year += 1
                else:
                    #If there are still rows to find if we move year forward, do so
                    if len(instruments_firm.loc[instruments_firm.AAR >= year]) > 0:
                        year += 1
                    else:
                        #otherwise, no instrument can be fetched for this firm: 
                        return None
            else:
                #e.g. if column WESCN_1994_1993hs4 does not exist, jump to next year i.e. try WESCN_1995_1994hs4
                year += 1
    else:
        #CVR is not in instruments at all. 
        return None
                
#%%

def construct_WES(df, instruments):
    instrument_allfirms = []
    prefix = find_instrument_prefix(instruments)

    starttime = datetime.datetime.now()
    for i, CVRNR in enumerate(df.CVRNR.unique()):
        entry_year = find_entry_year(CVRNR, df)
        WES = find_feasible_WES(CVRNR, entry_year, instruments=instruments, instrument_prefix=prefix)
        if WES is not None:
            WES.rename(columns={WES.columns[-1]:prefix}, inplace=True)
            instrument_allfirms.append(WES)
        
        if i in [5000, 10000, 20000, 40000, 80000]:
            print("Time passed since beginning, number of firms checked is " + str(i) + ": " + str(datetime.datetime.now() - starttime))

    return pd.concat(instrument_allfirms).reset_index(drop=True)

def firm_share_entry_year(CVRNR, entry_year, shares, prefix, double=True):
    year = entry_year - 1
    if CVRNR in shares.CVRNR.values:
        for year in range(int(entry_year), 2018):
            colname = construct_column_name(year, prefix, double=double, hs_level=None)
            if colname in shares.columns:
                if len(shares.loc[(shares["CVRNR"] == CVRNR) & (shares[colname] >= 0), colname]) > 0:
                    return year
    return False

def share_entry_year(df, shares):
    starttime = datetime.datetime.now()
    shares_allfirms = pd.DataFrame(columns=["CVRNR", "share_entry_year"])
    shares_allfirms["CVRNR"] = df.CVRNR.unique()
    prefix = find_instrument_prefix(shares)
    i = 0
    CVRNR = df.CVRNR.values[0]
    for i, CVRNR in enumerate(df.CVRNR.unique()):
        entry_year = find_entry_year(CVRNR, df)
        shares_allfirms.loc[shares_allfirms.CVRNR == CVRNR, "share_entry_year"] = firm_share_entry_year(CVRNR, entry_year, shares, prefix)

        if i in [5000, 10000, 20000, 40000, 80000]:
            print("Time passed since beginning, number of firms checked is " + str(i) + ": " + str(datetime.datetime.now() - starttime))

    return shares_allfirms

def insert_variable_as_column(df, variable):
    "Inserts the specified variable as a column in df. Simply a helper function for construct_WES()"
    if variable in ["WES", "WES_NMS", "WES_NON_CN"]:
        instruments = sal.load_basic_dataset("WorldExportSupply/"+variable+"_consistent")
        WES = construct_WES(df, instruments)
        df = pd.merge(df, WES, how="left", on=["CVRNR", "AAR"])
    elif variable == "WESCN":
        instruments = sal.load_basic_dataset("WorldExportSupply/WESCN")
        WESCN = construct_WES(df, instruments)
        df = pd.merge(df, WESCN, how="left", on=["CVRNR", "AAR"])
    elif variable == "CIP":
        instruments = sal.load_basic_dataset("ChineseImportCompetition/CIP")
        CIP = construct_WES(df, instruments)
        df = pd.merge(df, CIP, how="left", on=["CVRNR", "AAR"])
    return df

def insert_productshare_dummy(df, shares):
    share_years = share_entry_year(df, shares)
    #use of ">" means that if the base year that a firm has defined products from is, say 1996, the 
    #firm will have its nan-CIP converted to zero for years 1997 onward. This is consistent with the definition of
    #CIP and WESCN. They use base years from one year and flows from the year after.
    df["has_share"] = False

    for CVRNR in df.CVRNR:
        if CVRNR in share_years.CVRNR:
            year = share_years.loc[share_years.CVRNR == CVRNR, "share_entry_year"].values[0]
            if isinstance(year, (int, float)) and not isinstance(year, bool):
                df.loc[(df.CVRNR == CVRNR) & (df.AAR > year), "has_share"] = True

    return df


#%%
