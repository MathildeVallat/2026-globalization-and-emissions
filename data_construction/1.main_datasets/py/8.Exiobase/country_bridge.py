##############################################
#               Exiobase
##############################################


# %% Packages

"""
Construct a bridge from ISO2 countries into Exiobase countries/regions.
Uses the import_product_country.pkl file constructed when running Offshoring.py, so that must be run first.
"""
# Insert folder name here
this_folder = "Exiobase"
##########
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())


#%% Exiobase
year = 2001
df = pd.read_csv(r"H:\workdata\706651\Exiobase" + "/exiobase_pxp_" + str(year) + ".csv")
c_exio = pd.read_excel(r"H:\workdata\706651\Exiobase" + "/CountryMappingDESIRE.xlsx", keep_default_na=False, na_values=[""]) #c for countries
c_exio = c_exio[["ISO2", "Name", "UN region", "DESIRE code"]].rename(columns={"ISO2":"iso2", "Name":"name", "DESIRE code":"exio_region"}).copy()
c_baci = sal.load_basic_dataset("BACI/BACI.pkl")[["origin", "destination", "country_o", "country_d"]]

#iso2 and country names from BACI
c_baci = pd.concat([c_baci[["origin", "country_o"]].rename(columns={"origin":"iso2", "country_o":"name"}), 
                    c_baci[["destination", "country_d"]].rename(columns={"destination":"iso2", "country_d":"name"})], axis=0).drop_duplicates()

#iso2 and country names from import_product_flows.
ipc = sal.load_basic_dataset("Offshoring/imports_product_country.pkl")
c_sas = (pd.read_sas("I:/Workdata/706651/data/trade/" + "input/land_nogle" + ".sas7bdat", encoding="iso-8859-1")
         .rename(columns={"LAND_ALFA":"iso2", "LANDENAVN":"name"})
         .drop(columns="LAND_NUM"))

assert len([val for val in ipc.country.unique() if val not in c_sas.iso2.unique()]) == 0, "at least one iso2 code in ipc is not the country key"

#%%
#Construct c, the countries that need to be mapped FROM, in the final bridge. 
# Each of these countries must be mapped into an Exiobase country or region.
c = pd.concat([c_baci, c_sas], ignore_index=True).drop_duplicates(subset="iso2").reset_index(drop=True)
#Find those that we need to determine manually:
missing_c = c[~c.iso2.isin(c_exio.iso2.unique())].copy()
[val for val in ["QQ", "QS", "QU", "QW", "QX", "QZ", "XX"] if val in ipc.country.unique()]
#init container for the bridge (b)
b = pd.DataFrame(columns=["iso2", "exio_region", "name"])
#Build up the bridge gradually. Start off with those that we already have:
b = pd.concat([b, c_exio.dropna(subset=["iso2"])[["iso2", "exio_region", "name"]]])
#Construct a map from the missing iso2-codes to suitable 
#note that the "rest of world"-regions are: WF is Africa, WA is Asia and Pacific, WE is Europe, WL is America, WM is middle east.
missing_c_to_exio = {
    "YU":"WF",
    "ZR":"WF",
    "TF":"WF",
    "TP":"WA",
    "OP":"WM",
    "EF":"WE",
    "PZ":"WL",
    "QT":"WL",
    "XP":"WM",
    "YD":"WM",
    "XB":"WE",
    "XC":"WF",
    "XL":"WF",
    "SU":"WA",
    "DD":"WE",
    "CS":"WE",
    "XK":"WE",
    "XS":"WE",
    "VD":"WA",
    "XO":"AU",
    "XA":"WA",
    "XZ":"WA",
    "XR":"WA",
    "FÆ":"WE",
    "FS":"WE",
    "QQ":"WE",
    "QR":"WE",
    "QS":"WA",
    "QU":"WE",
    "QV":"WE",
    "QW":"WA",
    "QX":"WE",
    "QY":"WE",
    "QZ":"WA",
    "QF":"WE",
    "XX":"DE",
    "EU":"WE",
    "XM":"WE"
}
#Create map for missing countries
missing_c["exio_region"] = missing_c["iso2"].replace(missing_c_to_exio)
#Gather the bridge.
b = pd.concat([b, missing_c[["iso2", "exio_region", "name"]]], ignore_index=True)
#Export to the "intermediate data" folder
sal.save_final_dataset(b, "iso2_exio_region_bridge.pkl")


#%%
