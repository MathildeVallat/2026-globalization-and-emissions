##############################################
#               Exiobase
##############################################




""" Constructs/cleans the Exiobase product bridge """

#%%
# Insert folder name here
this_folder = "Exiobase"
##########
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())


#%%
xlsxfile = r"../input/HS_EXIOBASE2.0.xlsx"
df = pd.read_excel(xlsxfile, sheet_name="hs1996_exiobase_20bridge") \
     .rename(columns={"hs1996":"hs6", "exiobase_20":"exio_prod", "Unnamed: 2":"exio_prod_second"})
#Remove rows without an hs code
df = df[~df["hs6"].isna()].copy()
assert sum(df.duplicated()) == 0
df["hs6"] = df["hs6"].astype(int).astype(str)
df.loc[df["hs6"].apply(len) == 5, "hs6"] = "0" + df.loc[df["hs6"].apply(len) == 5, "hs6"]
assert df["hs6"].apply(len).unique()[0] == 6, "Some product codes don't have 6 digits"
#Move entries in second column into first column as separate rows
df = pd.concat([df, df[["hs6", "exio_prod_second"]][~df["exio_prod_second"].isna()].rename(columns={"exio_prod_second":"exio_prod"})], 
               axis=0, sort=True).drop(columns="exio_prod_second").sort_values("hs6").reset_index(drop=True)

hsnames = pd.read_excel(xlsxfile, sheet_name="hs1996_names", usecols=["HS96", "lib"]) \
            .rename(columns={"HS96":"hs6", "lib":"hsname"})
hsnames["hs6"] = hsnames["hs6"].astype(int).astype(str)
hsnames.loc[hsnames["hs6"].apply(len) == 5, "hs6"] = "0" + hsnames.loc[hsnames["hs6"].apply(len) == 5, "hs6"]


exionames = pd.read_excel(xlsxfile, sheet_name="exiobase_20_names", skiprows=2, usecols=["Code", "Name"]) \
              .rename(columns={"Code":"exio_prod", "Name":"exio_prodname"})
#Remove rows with no product code
exionames = exionames[~exionames["exio_prod"].isna()]

# %%
#Construct bridge with names
dff = (
    df.merge(hsnames, on="hs6", how="left")
    .merge(exionames, on="exio_prod", how="left")
)

# %%
def add_to_bridge(pairs, bridge=dff):
    # find exio_prodname
    for pair in pairs:
        prod = pair[1]
        hs6 = pair[0]
        prod_name = dff[dff.exio_prod == prod].drop_duplicates("exio_prod").exio_prodname
        row = pd.DataFrame({"exio_prod":[prod], "hs6":[hs6], "exio_prodname":prod_name})    
        bridge = bridge.append(row)
    return bridge
# %%
pairs = [
["950300", "p36"],
["851782", "p32"],
["851762", "p32"],
["851712", "p32"],
["852580", "p32"],
["854370", "p32"],
["870830", "p34"],
["852859", "p32"],
["854442", "p31"],
["611011", "p17"],
["852872", "p32"],
["852851", "p32"],
["850811", "p29"],
["852871", "p32"],
["851770", "p32"],
["852791", "p32"],
["611595", "p17"],
["030429", "p15.k"]]
dff = add_to_bridge(pairs, dff)

# %% Export the bridge
sal.save_final_dataset(dff, "hs6_exioprod_bridge_revised_manually.pkl")
# %% 