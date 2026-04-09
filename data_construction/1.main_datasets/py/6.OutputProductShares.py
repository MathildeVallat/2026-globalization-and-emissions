##############################################
#             OutputProductShares
##############################################



# %% Import packages
##########
# Insert folder name here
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

df = pd.concat(data_files, axis=0, sort=True).reset_index(drop=True).rename(columns={"year":"AAR", "jurnr":"CVRNR"})
#Insert a 0 in front of 5-digit codes, convert to string
df.loc[df["hs6"].apply(len) == 5, "hs6"] = "0" + df.loc[df["hs6"].apply(len) == 5, "hs6"]
#Collapse multiple entries in the same firm-year-product to one row
df = df.groupby(["CVRNR", "AAR", "hs6"]).sum().reset_index()
assert all(df.hs6.apply(lambda x: len(str(x))) == 6), "hs6-codes without 6 characters"
# %%
hs_levels = [6, 4, 2]
for hs in hs_levels:
    if hs != 6:
        df["hs" + str(hs)] = df.hs6.apply(lambda x: x[0:hs])
df["hs6_MS"] = df["vrd"] / df.groupby("AAR")["vrd"].transform("sum")*100
sal.save_final_dataset(df, "ProductSales.pkl")
def calculate_shares(df, years, hs_level):
    assert "AAR" in df.columns
    assert "CVRNR" in df.columns
    assert "hs" + str(hs_level) in df.columns
    assert "vrd" in df.columns
    if isinstance(years, float):
        years = [years]
    elif not isinstance(years, list):
        raise Exception("years must be a string or a list")

    df2 = df[df.AAR.isin(years)].groupby(["CVRNR", "hs" + str(hs)]).agg({"vrd":"sum"}).groupby(level="CVRNR").apply(lambda x: x/x.sum()).reset_index()
    df2.rename(columns={"vrd":"share_" + "_".join([str(int(y)) for y in years])}, inplace=True)
    return df2

#%%
#Container for the final datasets, one for each hs level
out = {}
years = sorted(df.AAR.unique())
years_list = years + [[years[0], years[0] - 1]]  + [[years[i + 1], years[i]] for i in range(0, len(years) - 1)]
for hs in hs_levels:
    out["hs" + str(hs)] = pd.DataFrame(columns=["CVRNR", "hs" + str(hs)])
    for years in years_list:
        df2 = calculate_shares(df, years, hs_level=hs)
        out["hs" + str(hs)] = out["hs" + str(hs)].merge(df2, on=["CVRNR", "hs" + str(hs)], how="outer")
    sal.save_final_dataset(out["hs" + str(hs)], "OutputProductShares" + "_hs" + str(hs) + ".pkl")

print(datetime.datetime.now() - starttime)
# %%

