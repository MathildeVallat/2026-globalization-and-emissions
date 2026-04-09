##############################################
#         OutputProductSharesExports
##############################################


# %% Import packages
##########
this_folder = "OutputProductShares"
##########
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())

starttime = datetime.datetime.now()
# %% Load domestic product level data
input_path = "I:/Workdata/706651/data/sales"
data_names = [data for data in os.listdir(input_path) if (data.startswith("sales_hs6_") and data.endswith(".csv"))]
data_files = []
for data_name in data_names:
    data_files.append(pd.read_csv(input_path + "/" + data_name, dtype={"jurnr":float, "hs6":str, "vrd":float, "year":float}))
df = pd.concat(data_files, axis=0, sort=True).reset_index(drop=True).rename(columns={"year":"AAR", "jurnr":"CVRNR", "vrd":"value"})
df = dsfuncs.update_CVRNR(df)
df.loc[df["hs6"].apply(len) == 5, "hs6"] = "0" + df.loc[df["hs6"].apply(len) == 5, "hs6"]
df = df.groupby(["CVRNR", "AAR", "hs6"]).sum().reset_index()

assert all(df.hs6.apply(lambda x: len(str(x))) == 6), "hs6-codes without 6 characters"

#%% Export product level data
data_path = "I:/Workdata/706651/data/trade"
data_names = [data for data in os.listdir(data_path) if (data[0:6] == "export" and data[-4:] == ".csv")]
# Load Fimport flows (UHDI)
data_files = []
for data_name in data_names:
    data_file = pd.read_csv(data_path + "/" + data_name).rename(columns = {"cvrnr":"CVRNR", "vrd":"value"})
    data_file = data_file[~data_file.CVRNR.isnull()].copy()
    data_file["AAR"] = int(data_name[6:10])
    data_file = dsfuncs.update_CVRNR(data_file)
    data_file = data_file.groupby(["CVRNR", "land", "VARE", "AAR"]).sum().reset_index()
    data_files.append(data_file[["CVRNR", "land", "value", "VARE", "AAR"]].copy())   
exp = pd.concat(data_files, axis=0, sort=True).reset_index(drop=True)
exp["VARE"] = exp.apply(lambda x: str(x["VARE"]), axis=1)
exp.loc[exp["VARE"].str.len() == 7, "VARE"] = "0" + exp.loc[exp["VARE"].str.len() == 7, "VARE"]
assert len(exp.loc[~(exp.VARE.str.len() == 8)]["VARE"]) == 0, "Some VARE / HS codes are not 8 digit!"
#Remove last 2 digits to get hs6
exp["hs6"] = exp["VARE"].apply(lambda x: x[0:6]) 
exp.drop(columns=["VARE", "land"], inplace=True)

#%% Merge the domestic sales data with export data.
dff = pd.concat([exp, df], sort=True, axis=0).groupby(["AAR", "CVRNR", "hs6"]).sum().reset_index()
#Remove rows with zero value or product 'HHHHHH'
dff = dff[dff.value > 0].copy()
dff = dff[dff["hs6"].apply(lambda x: "H" not in x)].copy()
# %% Calculate shares on hs6 level (other levels has not been implemented)
df = dff.copy()
del dff, exp
df["total"] = df.groupby(["AAR", "CVRNR"])["value"].transform("sum")
df["share"] = df["value"] / df["total"]
df.drop(columns="total", inplace=True)
#%% Save
sal.save_final_dataset(df, "ExportOutputProductShares" + "_hs6" + ".pkl")
print(datetime.datetime.now() - starttime)
#%%