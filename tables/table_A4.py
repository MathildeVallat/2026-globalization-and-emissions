################
#  TABLE A4
################


# %% This programme uses a panel dataset created in previous folder. 
this_folder = "Descriptive/Standard_summary_stats"
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/Offshoring/" + this_folder + "/code")
exec(open("../../../../pyfuncs/packages.py").read())
sys.path.append("../../../pyfuncs")
STATS = sal.initialize_STATS()

#%% Prepare offshoring data to construct tables at origin/country-year-level
sample_ids = sal.load_sample("main.pkl")[["CVRNR", "AAR"]]
ipc = sal.load_basic_dataset("Offshoring/imports_product_country")

O = sal.load_basic_dataset("Offshoring/offshoring")
assert len(O[O["CVRNR"].isin(list(ipc.CVRNR.unique()))].CVRNR.unique()) == len(O.CVRNR.unique()), \
        "Not all CVRNRs in O are in Imports"
assert O[O["CVRNR"].isin(list(ipc.CVRNR.unique()))].offshoring.sum() == O.offshoring.sum(), \
        "The amount of offshoring for firms in O is not equal to their offshoring in imports"
countries_to_drop = ["QU", "QV", "QW", "QX", "QY", "QZ"]
ipc = ipc[~ipc.country.isin(countries_to_drop)]

# %% Create D_offshoring_allyears from all_products
all_products = sal.load_basic_dataset("Offshoring/all_products.pkl")
ipc["hs4"] = ipc["hs6"].apply(lambda x: x[0:4])
ipc = ipc.merge(
    all_products[["CVRNR", "hs4"]].drop_duplicates(),
    how="left", on=["CVRNR", "hs4"], indicator="D_offshoring_allyears"
)
ipc["D_offshoring_allyears"] = ipc["D_offshoring_allyears"] == "both"

#%% Check if CVRNR are in IPC "consistent"
ipc = ipc.merge(sample_ids, how="left", on=["CVRNR", "AAR"], indicator=True)
ipc = ipc[ipc["_merge"] == "both"]
ipc = ipc[ipc.D_offshoring_allyears == True]
output_name_end = ""
# Groupby country
ipc = ipc[["AAR", "country", "import"]].groupby(["AAR", "country"]).sum().reset_index()
# Deflate
CPI = pd.DataFrame(statbank.PRIS112(years=[1995,2019])).rename_axis("AAR").reset_index()
ipc = ipc.merge(CPI, how="left", on="AAR")
ipc["import"] = ipc["import"].div(ipc.CPI)
ipc = ipc.rename(columns={"country":"iso2"})

# %% Load and merge country codes 
country_key = pd.read_stata("I:\Workdata\\706651\data\CEPII\BACI\input\country_codes_baci.dta")
country_key = country_key[["iso2", "country"]]
country_key.loc[country_key.country=="USA, Puerto Rico and US Virgin Islands", "country"] = "USA"
country_key.loc[country_key.country=="France(+DOM TOM)", "country"] = "France"
country_key.loc[country_key.country=="Norway, Svalbard and Jan Mayen", "country"] = "Norway"
# Change new member state countries to have "New Member State" as country name
nms_iso2_list = ["EE", "LV", "LT", "PL", "CZ", "SK", "HU", "SI", "BG", "RO", "MT", "CY"]
country_key.loc[country_key.iso2.isin(nms_iso2_list), "country"] = "New Member States (EU)"
ipc = ipc.merge(country_key, how="left", on="iso2")

# %% Calculate import share
ipc["total_import"] = ipc.groupby("AAR")["import"].transform("sum")
ipc["Share of Offshoring"] = ipc["import"].div(ipc.total_import)*100
ipc = ipc.sort_values("Share of Offshoring", ascending=False)

# %% Export
listoftextbls = []
# mean of years:
ipc_mean = ipc.groupby("country")["Share of Offshoring"].mean().reset_index()
ipc_mean = ipc_mean.sort_values("Share of Offshoring", ascending=False)
table = ipc_mean.head(10)[["country", "Share of Offshoring"]]
note = "The table shows the percentage of total offshoring that is accounted for by specific origin countries." +\
        " The reported share is the across year average among all sample years."
caption = "Top 10 offshoring origin countries"
table = table.rename(columns={"country":"Origin country"})  
listoftextbls.append(pytex.TexTable(table, caption=caption, note=note, label="ipcMean"))

pytex.write_tbls_to_latex(listoftextbls, filename="ImportOrigins")
# %%