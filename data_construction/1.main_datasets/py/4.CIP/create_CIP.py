##############################################
#               CIP
##############################################





# %% Packages
"""
    Calculates two variables: 
        1) The numerator of import penetration (imports from China to DK from outside manufacturing.)
        2) The Danish sales of a given NACE4 codes' products (PRODCOM-based). Used for the denominator of Imppen.
"""
# pylint: disable=undefined-variable
# %%
##########
this_folder = "ChineseImportCompetition"
##########
import os
user = {"FIWY6651":"Jonathan", "FFYF6651":"August"}.get(os.getlogin())
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())

starttime = datetime.datetime.now()

import importlib
import create_CIP_funcs

CPI = statbank.PRIS112()
years = range(1995, 2016+1)

# %% #### Step: Find Total flows of each HS-origin combination to/from denmark for each year: 1995-2020.
path = "I:/Workdata/706651/data/trade"

def f_trade(df):
    """ Defines the manipulations made to import data"""
    df = df.rename(columns={"cvrnr":"CVRNR"})[["CVRNR", "land", "vrd", "VARE", "AAR"]].copy()
    df = df[~df["CVRNR"].isna()].copy()
    df["VARE"] = df.apply(lambda x: str(x["VARE"]), axis=1)
    df.loc[df["VARE"].str.len() == 7, "VARE"] = "0" + df.loc[df["VARE"].str.len() == 7, "VARE"]
    assert len(df.loc[~(df.VARE.str.len() == 8)]["VARE"]) == 0, "Some VARE / HS codes are not 8 digit!"
    df["hs6"] = df["VARE"].apply(lambda x: x[:6])
    df = dsfuncs.update_CVRNR(df).groupby(["CVRNR", "land", "hs6", "AAR"]).sum().reset_index()
    return df

trade = {}
for direction in ["import", "export"]:
    data_files = create_CIP_funcs.load_all_yearly_datasets(path, direction, years, f_to_apply_to_df=f_trade)
    df = pd.concat(data_files, axis=0, sort=True).reset_index(drop=True)
    df["vrd"] = df["vrd"]/1000
    trade[direction] = df.copy()
    del data_files

#%% Firm data (to identify if an import/export flow is from within manufacturing or not (definition for final goods))

df = firm_funcs.load_firm_panel(1995, 2016, columns=["CVRNR", "NACE2"])
df = df[~df["NACE2"].isna()].reset_index()
df = dsfuncs.update_CVRNR(df).reset_index()
df.rename(columns={"NACE2":"NACE2_firm"}, inplace=True)
CVRNR_NACE2 = df.copy()

# %% Merge FIRM on import to know if import/export flow comes from manufacturing firm or not.
#Note: Some of these NACE2 codes are nan, in which case we implicitly count them as "outside of manufacturing".
for k in trade:
    trade[k] = trade[k].merge(CVRNR_NACE2[["AAR", "CVRNR", "NACE2_firm"]], how="left", on=["CVRNR", "AAR"])

# Merge NACE4 codes on:
hs6_nace4 = sal.load_basic_dataset(this_folder + "/hs6_nace4_bridge.pkl")

for k in trade:
    trade[k] = trade[k].merge(hs6_nace4, how="left", on="hs6")
    #Deflate
    trade[k]["vrd"] = trade[k].apply(lambda x: x["vrd"]/(CPI[x["AAR"]] / 100), axis=1)


import_dct = {"all_sectors": trade["import"].copy(), 
              "outside_manufacturing": trade["import"].loc[~trade["import"].NACE2_firm.isin(range(10, 34))].copy()}

#%% NACE4 level of imports. For final goods (outside manufacturing) and all imports. 
# And across countries or not.

for sector in ["all_sectors", "outside_manufacturing"]:
    df = import_dct[sector].copy()
    df = df[["NACE4", "land", "AAR", "vrd"]].groupby(["NACE4", "land", "AAR"]).sum().reset_index()
    sal.save_final_dataset(df, "Imports_NACE4_country_" + sector + ".pkl")
    sal.save_final_dataset(df[["AAR", "NACE4", "vrd"]].groupby(["AAR", "NACE4"]).sum().reset_index(),
                           "Imports_NACE4_total_" + sector + ".pkl")

#Save final goods imports also at the hs6-flow level (used for leakage rate calculations)
df = import_dct["outside_manufacturing"][["AAR", "NACE4", "hs6", "land", "vrd"]].groupby(["AAR", "NACE4", "hs6", "land"]).sum().reset_index()
sal.save_final_dataset(df, "Imports_NACE4_country_hs6_outside_manufacturing.pkl")

#%% NACE4 level of exports
sector = "all_sectors"
df = trade["export"].copy()
df = df[["NACE4", "land", "AAR", "vrd"]].groupby(["NACE4", "land", "AAR"]).sum().reset_index()
sal.save_final_dataset(df, "Exports_NACE4_country_" + sector + ".pkl")
sal.save_final_dataset(df[["AAR", "NACE4", "vrd"]].groupby(["AAR", "NACE4"]).sum().reset_index(),
                       "Exports_NACE4_total_" + sector + ".pkl")

# %% Load domestic product level data
path = "I:/Workdata/706651/data/sales"

def f_sales(df):
    """ The manuipulations to do to each sales_year dataset """
    df = df.rename(columns={"VNR":"VARE", "Vnr":"VARE", "vnr":"VARE", "jurnr":"CVRNR"})
    df = df[["AAR", "CVRNR", "VARE", "vrd"]].copy()
    df = df[df["VARE"] > 100].reset_index()
    df["VARE"] = df["VARE"].astype(str)
    df.loc[df["VARE"].str.len() == 9, "VARE"] = "0" + df.loc[df["VARE"].str.len() == 9, "VARE"]
    assert df.loc[~(df.VARE.str.len() == 10), "VARE"].sum() == 0, f"Some VARE codes are not 10 digit: {df.loc[~(df.VARE.str.len() == 8)]}"
    assert len(df.loc[df.VARE.str.len() == 10]) == len(df)
    df["hs6"] = df["VARE"].apply(lambda x: x[:6])
    return df

usecols = {2010:["jurnr", "VNR", "vrd"],
           2011:["jurnr", "Vnr", "vrd"],
           "rest":["jurnr", "vnr", "vrd"]}
data_files = create_CIP_funcs.load_all_yearly_datasets(path, "sales", years, insert_year=True, 
                                                       f_to_apply_to_df=f_sales, usecols=usecols)

df = pd.concat(data_files, axis=0, sort=True).reset_index(drop=True)
df = df.rename(columns={"vrd":"DK_sales"})

hs6_nace4 = sal.load_basic_dataset(this_folder + "/hs6_nace4_bridge.pkl")
df = df.merge(hs6_nace4, how="left", on=["hs6"])
df = df[~df["NACE4"].isna()].copy()
assert df["NACE4"].isna().sum() == 0
df = df[["AAR", "NACE4", "DK_sales"]].groupby(["AAR", "NACE4"]).sum().reset_index()

#Deflate
df["DK_sales"] = df.apply(lambda x: x["DK_sales"]/(CPI[x["AAR"]] / 100), axis=1)
#Save
sal.save_final_dataset(df, "PRODCOM_sales_NACE4.pkl")


#%% Calculate simply sums of turnover at the NACE4-level, from firm data
df = firm_funcs.load_firm_panel(1995, 2016, columns=["CVRNR", "OMS", "NACE4", "NACE2"])
df = df[~df["NACE4"].isna()].reset_index(drop=True)
df = dsfuncs.update_CVRNR(df).reset_index(drop=True)
df["NACE2"] = df["NACE2"].astype(int)
df = df[df["NACE2"].isin(list(range(10, 34)))].reset_index(drop=True)
df["NACE4"] = df["NACE4"].astype(int).astype(str)
assert df.loc[~(df.NACE4.str.len() == 4), "NACE4"].sum() == 0, f"Some NACE4 codes are not 4 digit: {df.loc[~(df.NACE4.str.len() == 4)]}"
df2 = df.groupby(["AAR", "NACE4"])["OMS"].sum().reset_index()
df2["OMS"] = df2.apply(lambda x: x["OMS"]/(CPI[x["AAR"]] / 100), axis=1)
sal.save_final_dataset(df2, "OMS_NACE4_manufacturing.pkl")


# %% Load domestic product level data
PROD_data_path = "I:/Workdata/706651/data/sales"
os.listdir(PROD_data_path)
data_names = [data for data in os.listdir(PROD_data_path) if (data[0:10] == "sales_hs6_" and data[-4:] == ".csv")]
data_files = []
data_name = data_names[0]
for data_name in data_names:
    data_file = pd.read_csv(PROD_data_path+"/"+data_name)
    data_files.append(data_file)
prod_sales = pd.concat(data_files, axis=0, sort=True).reset_index(drop=True)
prod_sales = prod_sales.rename(columns = {"year":"AAR"})
prod_sales.hs6 = prod_sales.hs6.astype(str)
#%%Ensure all hs6 codes are actually 6 digit
mask = (prod_sales.hs6.str.len() == 6)
prod_sales.loc[~mask]["hs6"]

prod_sales.loc[prod_sales["hs6"].str.len() == 5, "hs6"] = "0" + prod_sales.loc[prod_sales["hs6"].str.len() == 5, "hs6"]
assert len(prod_sales.loc[~(prod_sales.hs6.str.len() == 6)]["hs6"]) == 0, "Some HS codes are not 6 digit!"
prod_sales = prod_sales.rename(columns = {"vrd":"DK_sales", "jurnr":"CVRNR"})

prod_sales = dsfuncs.update_CVRNR(prod_sales)
# %% Create Total yearly Danish sales of each HS-level product (D_kt)

HS_digits = [6]
for HS_digit in HS_digits:
    df = prod_sales.copy()
    print("Level of HS products is " + str(HS_digit))
    df["HS"+ str(HS_digit)] = df.apply(lambda x: str(x["hs6"])[0:HS_digit], axis = 1)
    df = df[["DK_sales", "AAR", "HS"+str(HS_digit)]].groupby(["AAR", "HS"+str(HS_digit)]).sum().reset_index()
    df = df.merge(all_imports["HS"+str(HS_digit)], how="outer", on=["AAR", "HS"+ str(HS_digit)])
    df = df.rename(columns={"vrd":"import_vrd", "vrd_ALL":"import_vrd_ALL"})

    # Change exports to be negative value
    all_exports["HS"+str(HS_digit)]["minus_export_vrd"] = all_exports["HS"+str(HS_digit)]["export_vrd"]*(-1)
    df = df.merge(all_exports["HS"+str(HS_digit)], how="outer", on=["AAR", "HS"+ str(HS_digit)])

    # This is where we construct the domestic market variable: 
    df["Domestic_Market"] = df[["DK_sales", "import_vrd"]].sum(axis=1) 
    df = df.drop(columns={"minus_export_vrd"})

    # Save datasets aggregated at different levels
    sal.save_final_dataset(df[["HS"+str(HS_digit), "AAR", "Domestic_Market", "DK_sales", "import_vrd_ALL", "import_vrd", "export_vrd"]], "Domestic_Market_HS"+str(HS_digit)+".pkl")
    df[df["DK_sales"].isna()].AAR.unique()
    print(df[df["DK_sales"].isna()]["HS"+str(HS_digit)].unique())    

# %% Load domestic product level data
PROD_data_path = "I:/Workdata/706651/data/sales"
data_names = [data for data in os.listdir(PROD_data_path) if (data[0:5] == "sales" and data[5:9].isdecimal()  and data[-4:] == ".csv")]
data_files = []
for data_name in data_names:
    if data_name[5:9] == "2010":
        data_file = pd.read_csv(PROD_data_path+"/"+data_name, usecols=["vrd", "jurnr", "VNR", "branche"])        
        data_file = data_file.rename(columns={"VNR":"vnr"})
    elif data_name[5:9] == "2011":
        data_file = pd.read_csv(PROD_data_path+"/"+data_name, usecols=["vrd", "jurnr", "Vnr", "branche"])        
        data_file = data_file.rename(columns={"Vnr":"vnr"})
    else:    
        data_file = pd.read_csv(PROD_data_path+"/"+data_name, usecols=["vrd", "jurnr", "vnr", "branche"])
    data_file["AAR"] = int(data_name[5:9])
    data_files.append(data_file)

prod_sales = pd.concat(data_files, axis=0, sort=True).reset_index(drop=True)
prod_sales["vrd"] = prod_sales["vrd"]
prod_sales["VARE"] = prod_sales.vnr // 100
prod_sales = prod_sales.loc[prod_sales["VARE"] > 1]
prod_sales["VARE"] = prod_sales["VARE"].astype(str)
prod_sales = prod_sales.rename(columns = {"vrd":"DK_sales", "jurnr":"CVRNR"})
prod_sales = prod_sales.merge(cn8_nace, how="left", on=["VARE"])
df = prod_sales.copy()

# %% Aggregate to HS level
df = df[["DK_sales", "AAR", "NACE4"]].groupby(["AAR", "NACE4"]).sum().reset_index()
df = df.merge(all_imports["NACE4"], how="outer", on=["AAR", "NACE4"])
df = df.rename(columns={"vrd":"import_vrd", "vrd_ALL":"import_vrd_ALL"})
# Change exports to be negative value
all_exports["NACE4"]["minus_export_vrd"] = all_exports["NACE4"]["export_vrd"]*(-1)
df = df.merge(all_exports["NACE4"], how="outer", on=["AAR", "NACE4"])
# Create total domestic market variable:
df["Domestic_Market"] = df[["DK_sales", "import_vrd"]].sum(axis=1) # 
df = df.drop(columns={"minus_export_vrd"})
sal.save_final_dataset(df[["NACE4", "AAR", "Domestic_Market", "DK_sales", "import_vrd_ALL", "import_vrd", "export_vrd"]], "Domestic_Market_NACE4.pkl")
# %%