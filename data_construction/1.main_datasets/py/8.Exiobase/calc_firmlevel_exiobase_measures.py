##############################################
#               Exiobase
##############################################



# %% Packages

""" 
    This script relies upon the other scripts in the Exiobase folder as well as 
    the output shares from the OutputProductShares folder and importproductcountry dataframe from
    the Offshoring code, so must be run after they have been.
    The script calculates multiple variables: 
    - Average emission intensity of the outputs produced by a firm,
    - The number of products produced by a firm (in hs6 codes and in exiobase products)
    - Average emission intensity of the imports used by the firm, using actual (foreign) emission intensities as weights
    - Average emission intensity of the imports used by the firm, using Danish emission intensities as weights
"""
# Insert folder name here
this_folder = "Exiobase"
##########
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())
#%% 
ops = sal.load_basic_dataset("OutputProductShares/ExportOutputProductShares_hs6")
#Bridge
exio = sal.load_basic_dataset("Exiobase/hs6_exioprod_bridge")
names = exio.hs6.value_counts()[exio.hs6.value_counts() > 1].index
#For non-unique hs->exio_prod, add a suffix for later reference
exio.loc[exio.hs6.isin(names), "exio_prodname"] = exio.loc[exio.hs6.isin(names), "exio_prodname"] + "_weighted"
#Then remove duplicates from the key. T
exio = exio.drop_duplicates(subset="hs6")

#%% 2 variables: Number of exiobase produced and number of hs6 products produced
ops = ops.merge(exio, on="hs6", how="left", indicator=True)
print(ops["_merge"].value_counts())
print(ops.loc[ops["_merge"] == "left_only", "hs6"].value_counts())
assert all(ops[["hs6", "exio_prod"]].drop_duplicates().hs6.value_counts() == 1)
df = ops[["AAR", "CVRNR"]].drop_duplicates()
#Calculate the number of hs-codes for a firm
df = df.merge(ops.groupby(["AAR", "CVRNR"])["hs6"].count().reset_index(), on=["AAR", "CVRNR"], how="left").rename(columns={"hs6":"n_hs6"})
ser = ops.groupby(["AAR", "CVRNR"])["exio_prodname"].apply(pd.Series.nunique).reset_index().rename(columns={"exio_prodname":"n_exio_prods"})
df = df.merge(ser, on=["AAR", "CVRNR"], how="left")
assert all(df.n_hs6 > 0)
df.loc[df.n_exio_prods == 0, "n_exio_prods"] = np.nan
del ser

#Export
sal.save_final_dataset(df, "number_of_products.pkl")
del df
#%% 1 type of variable: Average emission intensity of the outputs of a firm (AEIO_[emsint_type])
df2 = sal.load_basic_dataset("Exiobase/exio_region_hs6_emsint_allyears")
df2 = df2[df2.exio_region == "DK"].copy()
df2 = df2.reset_index(drop=True)
#Restrict attention to years where Exiobase exists
ops = ops[ops.AAR.isin(df2.AAR.unique())].reset_index(drop=True).copy()
df = ops.merge(df2, on=["AAR", "hs6"], how="left", indicator="emsint_found")

#%% Calculate firm-level AEIO
# container for the final dataframe of firm-level average emission intensities of outputs
df_out = df[["AAR", "CVRNR"]].drop_duplicates().copy()
emsint_measures = ["S_total", "S_total_mean", "M_total", "M_total_mean"]
for ei_m in emsint_measures:    
    df3 = df[~df[ei_m].isna()].copy() 
                                   
    df3["total"] = df3.groupby(["AAR", "CVRNR"])["value"].transform("sum")
    df3["share"] = df3["value"] / df3["total"]

    #Calculate the components of the weighted sum 
    df3["weighted_ems"] = df3["share"] * df3[ei_m]

    df3 = df3.groupby(["AAR", "CVRNR"])["weighted_ems"].sum().reset_index().rename(columns={"weighted_ems":"AEIO_" + ei_m})
    #Merge with container
    df_out = df_out.merge(df3, on=["AAR", "CVRNR"], how="left")

#Export
sal.save_final_dataset(df_out, "average_emissionintensities_outputs")

# %% Find initial sample year for each firm:
init_sample = sal.load_sample("main_new_ubio")[["AAR", "CVRNR"]]
init_sample["init_year"] = init_sample[["AAR", "CVRNR"]].sort_values(["CVRNR", "AAR"]).groupby("CVRNR").transform("first")

# %%
# Construnct sample with init shares and time varying EI:
# Merge ops on init_year, thus every year gets same shares.
init_shares = init_sample.merge(ops[["AAR", "CVRNR", "value", "exio_prod", "hs6"]].rename(columns={"AAR":"init_year"}), how="left", on=["CVRNR", "init_year"])
init_shares = init_shares.merge(df2, how="left", on=["hs6", "AAR"])

df_out = init_shares[["AAR", "CVRNR"]].drop_duplicates().copy()

emsint_measures = ["S_total", "S_total_mean", "M_total", "M_total_mean"]
for ei_m in emsint_measures:    
    df3 = init_shares[~init_shares[ei_m].isna()].copy() 
                                    
    df3["total"] = df3.groupby(["AAR", "CVRNR"])["value"].transform("sum")
    df3["share"] = df3["value"]/df3["total"]

    #Calculate the components of the weighted sum 
    df3["weighted_ems"] = df3["share"] * df3[ei_m]

    df3 = df3.groupby(["AAR", "CVRNR"])["weighted_ems"].sum().reset_index().rename(columns={"weighted_ems":"AEIO_" + ei_m+"_init_share"})
    #Merge with container
    df_out = df_out.merge(df3, on=["AAR", "CVRNR"], how="left")

sal.save_final_dataset(df_out, "average_emissionintensities_outputs_init_shares")


# %% Construnct sample with time varying shares and initial EI:
# Merge EI on init_year, thus every year gets same shares.
init_EI = init_sample.merge(ops[["AAR", "CVRNR", "value", "exio_prod", "hs6"]], how="left", on=["CVRNR", "AAR"])
init_EI = init_EI.merge(df2.rename(columns={"AAR":"init_year"}), how="left", on=["hs6", "init_year"])

df_out = init_EI[["AAR", "CVRNR"]].drop_duplicates().copy()

emsint_measures = ["S_total", "S_total_mean", "M_total", "M_total_mean"]
for ei_m in emsint_measures:    
    df3 = init_EI[~init_EI[ei_m].isna()].copy() 
                                    
    df3["total"] = df3.groupby(["AAR", "CVRNR"])["value"].transform("sum")
    df3["share"] = df3["value"]/df3["total"]

    #Calculate the components of the weighted sum 
    df3["weighted_ems"] = df3["share"] * df3[ei_m]

    df3 = df3.groupby(["AAR", "CVRNR"])["weighted_ems"].sum().reset_index().rename(columns={"weighted_ems":"AEIO_" + ei_m+"_init_EI"})
    #Merge with container
    df_out = df_out.merge(df3, on=["AAR", "CVRNR"], how="left")

sal.save_final_dataset(df_out, "average_emissionintensities_outputs_init_EI")


#%% Average emission intensities on the input (import) side

ipc = sal.load_basic_dataset("Offshoring/imports_product_country")
emsint = sal.load_basic_dataset("Exiobase/exio_region_hs6_emsint_allyears")
exio_region = sal.load_basic_dataset("Exiobase/iso2_exio_region_bridge")

#Merge region first, then emission intensity
ipc = ipc.merge(exio_region, left_on="country", right_on="iso2", how="left")
ipc = ipc.merge(emsint, on=["AAR", "hs6", "exio_region"], how="left")

emsint_measures = ["S_total", "S_total_mean", "M_total", "M_total_mean"]
ipc = ipc[["AAR", "CVRNR", "hs6", "exio_region", "import", "exio_region"] + emsint_measures].copy()

#%% 
# container for the final dataframe of firm-level average emission intensities of inputs
df_out = ipc[["AAR", "CVRNR"]].drop_duplicates().copy()

ei_m = emsint_measures[0]
for ei_m in emsint_measures:    
    df3 = ipc[~ipc[ei_m].isna()].copy()  
                                       
    df3["total"] = df3.groupby(["AAR", "CVRNR"])["import"].transform("sum")
    df3["share"] = df3["import"] / df3["total"]

    #Calculate the components of the weighted sum 
    df3["weighted_ems"] = df3["share"] * df3[ei_m]

    df3 = df3.groupby(["AAR", "CVRNR"])["weighted_ems"].sum().reset_index().rename(columns={"weighted_ems":"AEII_" + ei_m})
    #Merge with container
    df_out = df_out.merge(df3, on=["AAR", "CVRNR"], how="left")

#%% Export
sal.save_final_dataset(df_out, "average_emissionintensities_inputs") 

#%% Average emission intensities of input (import side), weighted by Danish emission intensities

df2 = sal.load_basic_dataset("Exiobase/exio_region_hs6_emsint_allyears")
df2 = df2[df2.exio_region == "DK"].copy()
df2 = df2.reset_index(drop=True)

ipc = sal.load_basic_dataset("Offshoring/imports_product_country")
ipc = ipc[["AAR", "CVRNR", "hs6", "import"]].copy()
df_out = ipc[["AAR", "CVRNR"]].drop_duplicates().copy()

df2 = ipc.merge(df2, on=["AAR", "hs6"], how="left")

emsint_measures = ["S_total", "S_total_mean", "M_total", "M_total_mean"]
for ei_m in emsint_measures:    
    df = df2[~df2[ei_m].isna()].copy() 
                                   
    df["total"] = df.groupby(["AAR", "CVRNR"])["import"].transform("sum")
    df["share"] = df["import"] / df["total"]

    #Calculate the components of the weighted sum 
    df["weighted_ems"] = df["share"] * df[ei_m]

    df = df.groupby(["AAR", "CVRNR"])["weighted_ems"].sum().reset_index().rename(columns={"weighted_ems":"AEII_DK_" + ei_m})
    #Merge with container
    df_out = df_out.merge(df, on=["AAR", "CVRNR"], how="left")

#%% Export

sal.save_final_dataset(df_out, "average_emissionintensities_inputs_DK")


#%%
