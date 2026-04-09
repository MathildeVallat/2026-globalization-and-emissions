##############################################
#               CIP
##############################################





# %% Import packages
##########
# Insert folder name here
this_folder = "ChineseImportCompetition"
##########
import os
user = {"FIWY6651":"Jonathan", "FFYF6651":"August"}.get(os.getlogin())
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())

#%%
cn8_nace = pd.read_stata("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/ChineseImportCompetition/input/cn8_nace.dta")
cn8_nace["cn8"] = cn8_nace["cn8"].astype(str)
cn8_nace["nace"] = cn8_nace["nace"].astype(str)
cn8_nace = cn8_nace.rename(columns={"nace":"NACE4"})
cn8_nace.loc[cn8_nace["cn8"].str.len() == 7, "cn8"] = "0" + cn8_nace.loc[cn8_nace["cn8"].str.len() == 7, "cn8"]
cn8_nace.loc[cn8_nace["NACE4"].str.len() == 3, "NACE4"] = "0" + cn8_nace.loc[cn8_nace["NACE4"].str.len() == 3, "NACE4"]
cn8_nace = cn8_nace.rename(columns={"cn8":"VARE"})
cn8_nace["cn6"] = cn8_nace["VARE"].apply(lambda x: x[0:6])
cn6_nace = cn8_nace[["NACE4", "cn6"]].drop_duplicates(["NACE4", "cn6"]).copy().reset_index(drop=True)
cn6_nace = cn6_nace.rename(columns={"cn6":"hs6"})
cn6_nace[cn6_nace.duplicated("hs6", keep=False)].sort_values("hs6")
cn6_nace["duplicated"] = cn6_nace.duplicated("hs6", keep=False)
cn6_nace = cn6_nace.drop_duplicates("hs6").copy()
#Convert nace codes to int to match the data type in the sample dataframe..
cn6_nace["NACE4"] = cn6_nace["NACE4"].astype(int).astype(str)
cn6_nace = cn6_nace[["hs6", "NACE4"]].copy()
#%% Export
sal.save_final_dataset(cn6_nace, "hs6_NACE4_bridge")

