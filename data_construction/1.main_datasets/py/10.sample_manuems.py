##############################################
#             Sample ManuEms
##############################################


""" Assembles emission data """
#%%
# Insert folder name here
this_folder = "Sample_selection"
consistent = True
##########
import os
user = {"FIWY6651":"Jonathan", "FFYF6651":"August"}.get(os.getlogin())
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/Offshoring/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())
sys.path.append("../../pyfuncs")
import add_instruments


STATS = sal.initialize_STATS()

#%%
PRTR_EUETS = sal.load_basic_dataset("PRTR_EUETS/PRTR_EUETS")
ENERGI = sal.load_basic_dataset("ENERGI/ENERGI")
#Calculate a total energy use variable in ENERGI
fuels = [f + "_GJ" for f in ["STENKUL", "KOKS", "TRAEAFFALD", "AFFALD", "HALM", "TRAEPILLER", "MOTORBENZIN", "GASDIESEL",
                             "FUELOLIE", "SPILDOLIE", "AUTOGAS", "LPG", "BYGAS", "BIOGAS", "EL", "PETROL", "NATURGAS",
                             "RAFFINADERIGAS"]]
ENERGI["TOTAL_GJ"] = ENERGI[fuels].sum(axis=1)
ff_ng = ["STENKUL", "KOKS", "FUELOLIE", "SPILDOLIE", "GASDIESEL", "MOTORBENZIN", "PETROL"]
gas = ["NATURGAS", "LPG", "AUTOGAS", "BYGAS", "BIOGAS", "RAFFINADERIGAS"]
bio = ["TRAEAFFALD", "AFFALD", "HALM", "TRAEPILLER"]
ENERGI["FF_GJ"] = ENERGI[[f+"_GJ" for f in ff_ng]].sum(axis=1)
ENERGI["GAS_GJ"] = ENERGI[[f+"_GJ" for f in gas]].sum(axis=1)
ENERGI["BIO_GJ"] = ENERGI[[f+"_GJ" for f in bio]].sum(axis=1)

df = pd.merge(PRTR_EUETS, ENERGI, how="outer", on=["CVRNR", "AAR"])
CO2_vars = ["EMS_fuels_CO2", "EMS_ENERGI_CO2", "EMS_ENERGI_CO2_ALL", "EMS_ENERGI_CO2ubio", 
            "EMS_ENERGI_CO2ubio_ALL", "EMS_EL_FJERNVARME_CO2ubio"]

GJ_vars = ["EL_GJ", "TOTAL_GJ", "FF_GJ", "GAS_GJ", "BIO_GJ"]
usecols = ["CVRNR", "AAR", "CO2_ETS"] + CO2_vars + ["CO2_PRTR", "CH4"] + GJ_vars
df = df[usecols].copy()

#Change units from ENERGI of CO2 to tons rather than 1000 tons
for CO2_var in CO2_vars:
    df[CO2_var] = df[CO2_var]*1000

# %% Create empty lists to store yearly datasets in
ManuEmsouter_list = []
MISSING_FIRMS = []
FIRM_list = []
# %% Create pollutant key and years object
years = range(1995, 2017+1)
manufacturing = list(range(10, 33+1))
# %%
firm_vars = ["CVRNR", "AAR", "NACE2", "NACE3", "NACE4", "NACE5", "GF_BRANCHE_07", "GF_GR127_DB07", "KAPITAL", \
             "OMS", "AARE", "MVRD", "XVRD", "employment", "VTV_calculated", "SALGIALT", "GF_OMS", "GF_VTV", "OMS_FIGT", "VAERK"]

# %% Load CPI from Statbank
CPI = statbank.PRIS112(years=[1995,2019])

# %% Merge EMISSIONSyear on FIRMyear
refineries = sal.load_basic_dataset("ENERGI/refineries")
year = 1995
for _, year in enumerate(years):
    print("\n\nYear is " + str(year) + ":\n")
    FIRM = firm_funcs.load_firm_data(year, firm_vars)

    assert FIRM.duplicated("CVRNR").sum() == 0, "Duplicated CVR-numbers in FIRM"
    assert "AAR" in FIRM.columns, "Year is not in FIRM"

    #VTV_calculated takes the place of GF_VTV in the years the latter does not exist (1995-1998)
    if "VTV_calculated" in FIRM.columns:
        FIRM.rename(columns={"VTV_calculated":"GF_VTV"}, inplace=True)

    #Change units from DKK to 1000 DKK for selected variables (rest should already be in 1000DKK)
    for col in ["MVRD", "XVRD", "OMS_FIGT", "GF_VTV"]:
        if col in FIRM.columns:
            FIRM[col] = FIRM[col] / 1000

    #Deflate monetary columns (baseline year is 2015)
    for col in ["OMS", "KAPITAL", "AARE", "MVRD", "XVRD", "GF_VTV", "SALGIALT", "GF_OMS", "OMS_FIGT"]:
        if col in FIRM.columns:
            FIRM[col] = FIRM[col] / (CPI[year] / 100)

    combinevars = [
        {"from": "OMS_FIGT", "to":"OMS"},
        {"from":"VAERK", "to":"employment"}
    ]
    if year <= 1998:
        for dct in combinevars:
            to = dct["to"]
            frm = dct["from"]
            FIRM.loc[:, to+"_from_"+frm] = False
            FIRM.loc[((FIRM[to].isna()) & (FIRM[frm] > 0)), to+"_from_"+frm] = True #creates a dummy
            FIRM.loc[((FIRM[to].isna()) & (FIRM[frm] > 0)), to] = FIRM.loc[(FIRM[to].isna()) & (FIRM[frm] > 0), frm] #replaces value

    # Change oil refineries to industry 19
    index = FIRM["CVRNR"].isin(refineries)

    if index.sum() > 0:
        FIRM.loc[index, "GF_BRANCHE_07"] = 192000
        FIRM.loc[index, "NACE2"] = 19
        FIRM.loc[index, "NACE4"] = 1920
        if "GF_GR127_DB07" in FIRM.columns:
            FIRM.loc[index, "GF_GR127_DB07"] = 190000

    FIRM["KAP_emp_ratio"] = FIRM["KAPITAL"] / FIRM["employment"]

    # Merge
    ManuEmsouter = pd.merge(df[df["AAR"] == year], FIRM, how="outer", left_on=["CVRNR", "AAR"], right_on=["CVRNR", "AAR"])

    #Look only at manufacturing:
    print("\nBy restricting firms to be manufacturing, we remove " + \
        str(len(ManuEmsouter[~(ManuEmsouter.NACE2.isin(manufacturing))])) + " observations.\n")
    ManuEmsouter = ManuEmsouter[ManuEmsouter.NACE2.isin(manufacturing)].copy()

    # calculate market share using OMS and groupby
    ManuEmsouter["MS_OMS"] = ManuEmsouter.OMS/ManuEmsouter.OMS.sum()*100

    ManuEmsouter_list.append(ManuEmsouter)

    print(str(year) +": Observations with outer join: " + str(len(ManuEmsouter)))
    del FIRM

# %% Create emission firm datasets and calculate summary stats
# This is this panel for which we have Emissions OR Firm variables: 
ManuEms = pd.concat(ManuEmsouter_list, sort=True).reset_index(drop=True)
sum_vars = CO2_vars + ["OMS", "employment", "KAPITAL", "MVRD", "XVRD", "GF_VTV", "SALGIALT", "AARE"] + GJ_vars
select_vars = ["NACE4", "NACE2", "NACE3", "GF_BRANCHE_07"] #, "GF_GR127_DB07"]

# %% Change CVRNRS to be consistent over time:
ManuEms = dsfuncs.id_consistency(ManuEms[sum_vars+select_vars+["CVRNR", "AAR"]], select_vars, sum_vars=sum_vars)
offshoring = sal.load_basic_dataset("Offshoring/offshoring")
offshoring_columns = [c for c in offshoring.columns if c not in ["CVRNR", "AAR"]]
ManuEms = pd.merge(ManuEms, offshoring, how="left", on=["CVRNR", "AAR"])
ManuEms.loc[:, offshoring_columns] = ManuEms.loc[:, offshoring_columns].fillna(0)
del offshoring, offshoring_columns
for CO2_var in CO2_vars:
    assert (ManuEms[CO2_var] < 0).sum() == 0, "Some of firms have negative emissions"

# %% Add calculated variables
# OMS intensities:
for var in CO2_vars + ["EL_GJ"]:
    if var in ManuEms.columns:
        ManuEms[var+ "_int"] = ManuEms[var] / ManuEms["OMS"]

for var in CO2_vars + ["EL_GJ"]:
    if var in ManuEms.columns:
        ManuEms[var+ "_VTV_int"] = ManuEms[var] / ManuEms["GF_VTV"]

#Electricity share of total energy use
ManuEms["EL_GJ_share"] = ManuEms["EL_GJ"] / ManuEms["TOTAL_GJ"]

# Naturgas share of total energy use:
ManuEms["GAS_GJ_share"] = ManuEms["GAS_GJ"] / ManuEms["TOTAL_GJ"]

# Fossil FUels (excluding natural-gas) share of total energy use.
ManuEms["FF_GJ_share"] = ManuEms["FF_GJ"] / ManuEms["TOTAL_GJ"]

# Fossil FUels (excluding natural-gas) share of total energy use.
ManuEms["BIO_GJ_share"] = ManuEms["BIO_GJ"] / ManuEms["TOTAL_GJ"]

# %% Save
sal.save(ManuEms, "ManuEms.pkl")
