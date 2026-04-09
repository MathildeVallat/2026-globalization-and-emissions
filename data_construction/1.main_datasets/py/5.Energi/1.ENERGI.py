##############################################
#               Energi
##############################################







""" 
This code loads the registre ENERGI and related data sets in order to create firm-level emissions of energy related pollutants.
"""
# %%

this_folder = "ENERGI"
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())
import calc_emiscoef

starttime = datetime.datetime.now() 

# %% Functions to run the script
def load_ENERGI(year):
    ENERGIyear = pd.read_sas("H:/rawdata/706651/" + "ENERGI" + str(year) + ".sas7bdat", encoding="iso-8859-1")
    return ENERGIyear

def construct_full_ENERGI():
    years = [1995, 1996, 1997, 1999, 2001, 2003, 2005, 2007, 2009, 2012, 2014, 2016]
    for year in years:
        print("Year: " + str(year) + ".")
        ENERGIyear = load_ENERGI(year)
        #Year-specific fixes:
        if year == 2012:
            for col in ENERGIyear.columns:
                if "_GJ_SUM" in col:
                    ENERGIyear.rename({col:col.replace("GJ_SUM", "GJ")}, axis="columns", inplace=True)

        #Delete rows with missing CVRNRs
        ENERGIyear = ENERGIyear[ENERGIyear.CVRNR != '  .']

        #Check for exact duplicates
        if ENERGIyear.duplicated().sum() > 0:
            raise Exception("Multiple observations are identical")

        print("Duplicated CVR-numbers: " + str(ENERGIyear.duplicated("CVRNR").sum()) + ". We sum observations across.")
        ENERGIyear = ENERGIyear.groupby("CVRNR").sum().reset_index()
        
        if "AAR" not in ENERGIyear.columns:
            ENERGIyear["AAR"] = year

        #Convert CVRNR to float to match firm data
        ENERGIyear["CVRNR"] = ENERGIyear["CVRNR"].astype(float)

        #Merge the DB07 industry code onto it from firm
        firmyear = firm_funcs.load_firm_data(year, columns=["CVRNR", "GF_BRANCHE_07", "OMS"])
        ENERGIyear = ENERGIyear.merge(firmyear, how="left", on="CVRNR")
        
        #Merge NR117 code onto it
        db07formats = pd.read_csv("I:/Workdata/706651/data/industry/" + "DB07_GR127_to_NR117" + ".csv")
        ENERGIyear = ENERGIyear.merge(db07formats, how="left", on="GF_BRANCHE_07")

        #Concatenate:
        if year == years[0]:
            ENERGI = ENERGIyear
        else:
            ENERGI = pd.concat([ENERGI, ENERGIyear], sort=False)
    ENERGI.reset_index(drop=True, inplace=True)
    return ENERGI

def aggregate_fuels(df, mapping, drop_original_col=True):
    """ Use the F123 mapping to fuels to replace column names in original df"""
    assert isinstance(mapping, pd.DataFrame)
    assert len(mapping.columns) == 1
    assert not any(mapping.index == mapping["Fuel_name"])

    columns_to_drop = []
    for col in df.columns:

        if bool(re.match("^(f|F)[0-9]{3}", col)):
            code_in_col = re.match("^(f|F)[0-9]{3}", col).group(0)
            fuel_name = mapping.loc[code_in_col.upper(), "Fuel_name"]
            if len(col) > 4:
                #If the third digit (fourth character) is 4, it means it is Kroner. So delete the _GJ
                #from the variable name, as it is obviously a mistake
                if len(col) == 7 and col[3] == "4" and col[-3:] == "_GJ":
                    end_of_colname = ""
                else:
                    end_of_colname = col[4:]
            else:
                end_of_colname = ""
            new_name = fuel_name + end_of_colname
            #If column already exists, sum them so only one exists
            if new_name in df.columns:
                print(new_name + " already exists. Adding values into " + new_name + ".")
                df[new_name] = df[[new_name, col]].sum(axis=1)
            else:
                df[new_name] = df[col]
            if drop_original_col:
                columns_to_drop.append(col) 
        #Hard-coded fixes due to spelling errors:
        elif "PERTOL" in col:
            if col.replace("PERTOL", "PETROL") in df.columns:
                df[col.replace("PERTOL", "PETROL")] = df[[col.replace("PERTOL", "PETROL"), col]].sum(axis=1)
            else:
                df[col.replace("PERTOL", "PETROL")] = df[col]
            columns_to_drop.append(col)
        elif "NATIRGAS" in col:
            if col.replace("NATIRGAS", "NATURGAS") in df.columns:
                df[col.replace("NATIRGAS", "NATURGAS")] = df[[col.replace("NATIRGAS", "NATURGAS"), col]].sum(axis=1)
            else:
                df[col.replace("NATIRGAS", "NATURGAS")] = df[col]
            columns_to_drop.append(col)

    df.drop(columns_to_drop, axis="columns", inplace=True)
    return df

def identify_refineries(df):
    assert "RAFFINADERIGAS_GJ" in df.columns
    refineries = list(df[df["RAFFINADERIGAS_GJ"] > 0]["CVRNR"].unique())
    return refineries


def modify_industry_codes(df, refineries, only_NR117=False):
    # Hard coded changes to two observations:
    #Modify industry codes of oil refineries (Those who use refinery gas)
    index = df["CVRNR"].isin(refineries)
    df.loc[index, "NR117"] = 190000
    if not only_NR117:
        df.loc[index, "GF_BRANCHE_07"] = 192000
        df.loc[index, "GF_GR127_DB07"] = 19000
    return df

def calculate_industry_shares(df, refineries):
    #Calculate market shares in each year. This also takes turnover for firms not covered in the survey into account
    total_oms = pd.DataFrame(columns=["AAR", "NR117", "OMS"])
    for year in df["AAR"].unique():
        firm = firm_funcs.load_firm_data(year, columns=["AAR", "CVRNR", "GF_BRANCHE_07", "OMS"])
        db07formats = pd.read_csv("I:/Workdata/706651/data/industry/" + "DB07_GR127_to_NR117" + ".csv")

        firm = firm.merge(db07formats[["GF_BRANCHE_07", "NR117"]], how="left", on="GF_BRANCHE_07")
        firm = modify_industry_codes(firm, refineries, only_NR117=True)

        total_oms = pd.concat([total_oms, firm.groupby(["AAR", "NR117"]).agg({"OMS":"sum"}).reset_index()])
    total_oms.rename(columns={"OMS":"OMS_total"}, inplace=True)
    df = df.merge(total_oms, on=["AAR", "NR117"], how="left")
    df["MS_OMS_NR117"] = df["OMS"] / df["OMS_total"]
    df.drop(columns="OMS_total", inplace=True)
    return df

def calculate_emissions(df, coefs):
    """ Calculate emissions from emission coefficients"""
    print("Calculating emissions from coefficients")
    fuels = coefs.index.get_level_values("Fuel").unique()
    pollutants = ["CO2", "NOX", "CO2ubio"]
    skip_fuels = []
    for fuel in fuels:
        for pol in pollutants:
            if fuel + "_GJ" in df.columns:
                df["EMS_" + fuel + "_" + pol] = np.nan
            elif fuel == "OUTPUT_EMIS":
                df["EMS_OUTPUT_" + pol] = np.nan
            else:
                skip_fuels.append(fuel)
                print("Fuel " + fuel + " is not present, no column will be created for emissions of " + pol + ".")


    missing_coef_industries = []

    for index, row in df.iterrows():
        year = row["AAR"]
        industry = row["NR117"]
        if industry not in coefs.index.get_level_values(1).unique():
            if industry not in missing_coef_industries and not math.isnan(industry):
                missing_coef_industries.append(industry)
        else:
            for pol in pollutants:
                for fuel in fuels:
                    if fuel not in skip_fuels:
                        emis_coef = coefs.loc[(year, industry, pol, fuel)][0]
                        if fuel == "OUTPUT_EMIS":
                            df.loc[index, "EMS_OUTPUT_" + pol] = emis_coef * df.loc[index, "MS_OMS_NR117"] #(df.loc[index, "OMS"] / total_oms.loc[(year, industry)][0])
                        else:
                            df.loc[index, "EMS_" + fuel + "_" + pol] = emis_coef * df.loc[index, fuel + "_GJ"]

    print("Missing industries were:")
    print(missing_coef_industries)
    #Finally we add two columns for each pollutant (pol):
    #EMS_pol_fuels, EMS_ENERGI (the total)
    #EL_FJERNVARME is excluded from relevant_fuels to preserve the CO2-variable used in the analyses so far.
    relevant_fuels = [fuel for fuel in fuels if fuel not in skip_fuels and "OUTPUT_EMIS" not in fuel and "EL_FJERNVARME" not in fuel]
    for pol in pollutants:
        df["EMS_fuels_" + pol] = df[["EMS_" + fuel + "_" + pol for fuel in relevant_fuels]].sum(axis=1)
        df["EMS_ENERGI_" + pol] = df[["EMS_fuels_" + pol, "EMS_OUTPUT_" + pol]].sum(axis=1)
        df["EMS_ENERGI_" + pol + "_ALL"] = df[["EMS_ENERGI_" + pol, "EMS_EL_FJERNVARME_" + pol]].sum(axis=1)

    return df

# %%
ENERGI = construct_full_ENERGI()

#%% Use fuel mapping to sum columns
mapping = calc_emiscoef.get_fuel_names_dict()
ENERGI = aggregate_fuels(ENERGI, mapping)

# %%
missing_fuels = []
fuel = "STENKUL"
fuels = mapping[~mapping["Fuel_name"].str.contains("_")].drop_duplicates()["Fuel_name"].tolist()

#fuels with different data structure:
other_structure_fuels = ["HALM", "MOTORBENZIN", "AUTOGAS", "OVERSKUDSVARME", "EL", "FJERNVARME", "RAFFINADERIGAS"] # Halm appears different than the others.
fuels.remove("HALM")
purposes = ["LET", "TUNG", "OPV"]
for fuel in fuels:
    # In years where we have LET, TUNG and OPV they should summarize to toal GJ.
    total_vars_1999 = [fuel+"LET", fuel+"TUNG", fuel+"OPV"]
    total_vars_2009 = [fuel+"_LET", fuel+"_TUNG", fuel+"_OPVARM"]
    # Fix inconsistency in 1999:
    # DST reports GJ and some other unit to be the same. Probably someone forgot to multiply and just copied the rows.
    missing_purpose = 0
    for purp in purposes:
        # Assert that GJ and "other-unit" (presumably weight/m3) is equal. If this is the case something has to be changed!
        if fuel+purp not in ENERGI.columns:
            print(fuel+purp +" not in columns")
            missing_fuels.append(fuel+purp)
            missing_fuels.append(fuel)
            missing_purpose +=1
            continue
        else:
            ENERGI[fuel+"_"+purp+"_GJ"] = np.nan
            ENERGI.loc[ENERGI["AAR"].isin(range(1996, 2006)), fuel+"_"+purp+"_GJ"] = ENERGI[fuel+purp+"_GJ"]
        assert ENERGI[ENERGI.AAR == 1999][fuel+purp].sum() == ENERGI[ENERGI.AAR == 1999][fuel+purp+"_GJ"].sum(), fuel +" "+purp+" are not identical"  
    if missing_purpose == 0:
        for purp in ["LET", "TUNG", "OPV"]:
            ENERGI.loc[ENERGI.AAR == 1999, fuel+"_"+purp+"_GJ"] = ENERGI[fuel+"_GJ"]*(ENERGI[fuel+purp].div(ENERGI[total_vars_1999].sum(axis=1)))
    if fuel+purp in missing_fuels:
        continue
    # Fix inconsistency in 2009:
    # Variables are measured in a strange way, and stored in other column.
    # Hopefully the split between purposes is still corect, thus total GJ can be split to TUNG, LET and OPV.  
    if fuel in ["EL", "FJERNVARME", "RAFFINADERIGAS"]:
        continue
    for purp in ["LET", "TUNG", "OPVARM"]:
        purp_name = purp
        if purp == "OPVARM":
            purp_name = "OPV"
        assert ENERGI.loc[ENERGI.AAR == 2009, fuel+purp_name+"_GJ"].isna().all(), fuel +" "+purp+" already exists in 2009"
        ENERGI.loc[ENERGI.AAR == 2009, fuel+"_"+purp_name+"_GJ"] = ENERGI[fuel+"_GJ"]*(ENERGI[fuel+"_"+purp].div(ENERGI[total_vars_2009].sum(axis=1)))
    ENERGI[fuel+"_TOTAL_GJ"] = ENERGI[[fuel+"_"+p+"_GJ" for p in purposes]].sum(axis=1)

print("Total variablen skal laves ægte. Kan ikke være sum af formål, når der er år hvor det split ikke findes. Lav den med de fuels, hvor splittet fungerer.")
print("Få flere fuels til at fungere fra energidata")

# %% Save Energi data where purpose is split.
ENERGI_MIX = ENERGI[["CVRNR", "AAR"]+[f+"_"+p+"_GJ" for f in fuels for p in ["TOTAL", "LET", "TUNG", "OPV"] if f not in other_structure_fuels]].copy()
print(ENERGI_MIX.groupby("AAR").sum())

#%% 
refineries = identify_refineries(ENERGI)
ENERGI = modify_industry_codes(ENERGI, refineries)
ENERGI = calculate_industry_shares(ENERGI, refineries)

# Hardcoded change to oilrefineres - change LPG to RAFFINADERIGAS from 2007 and onwards.
    # As DST stops asking about this.
idx_to_change = ENERGI[(ENERGI.AAR >= 2007) & (ENERGI.NR117 == 190000)].index
ENERGI.loc[idx_to_change, "RAFFINADERIGAS_GJ"] = ENERGI.LPG_GJ
ENERGI.loc[idx_to_change, "RAFFINADERIGAS_KR"] = ENERGI.LPG_KR
ENERGI.loc[idx_to_change, "LPG_GJ"] = np.nan
ENERGI.loc[idx_to_change, "LPG_KR"] = np.nan

# %% Emission coefficients
#Calculate and save to disk
calc_emiscoef.calculate_emissions_coefs()
#Use saved files to generate coefs objects
coefs = calc_emiscoef.construct_coefs()
# %%
#Add a new column called EL_FJERNVARME_GJ, which is used for indirect emissions from electricity and decentral heating.
ENERGI["EL_FJERNVARME_GJ"] = ENERGI["EL_GJ"] + ENERGI["FJERNVARME_GJ"]
ENERGI = calculate_emissions(ENERGI, coefs)

# %% Save 
sal.save_final_dataset(ENERGI, "ENERGI.pkl")
print(datetime.datetime.now() - starttime)
# %%
