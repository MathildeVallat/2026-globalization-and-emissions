################
#  TABLE A2
################


# %%Packages:
this_folder = "Descriptive/Energy_inputs"
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/Offshoring/" + this_folder + "/code")
exec(open("../../../../pyfuncs/packages.py").read())


#%% Load data and merge with Energi
df = sal.load_sample("main")[["CVRNR", "AAR", "EMS_ENERGI_CO2"]]
E = sal.load_basic_dataset("ENERGI/ENERGI")

fuels = ["STENKUL", "KOKS", "TRAEAFFALD", "AFFALD", "TRAEPILLER", "MOTORBENZIN", "GASDIESEL",
         "FUELOLIE", "SPILDOLIE", "LPG", "BYGAS", "BIOGAS", "PETROL", "NATURGAS",
         "RAFFINADERIGAS", "OUTPUT"]
select_vars = ["GF_BRANCHE_07"]
sum_vars = ["EMS_" + f + "_CO2" for f in fuels]
E[sum_vars] = E[sum_vars] * 1000
E = dsfuncs.id_consistency(E[["CVRNR", "AAR"] + select_vars + sum_vars], select_vars=select_vars, sum_vars=sum_vars)
df = df.merge(E.drop(columns=["GF_BRANCHE_07"]), how="left", on=["CVRNR", "AAR"])

#%% Create table of average emission shares
df[sum_vars] = df[sum_vars].div(df["EMS_ENERGI_CO2"], axis=0)
out = df[sum_vars].mean(axis=0).sort_values(ascending=False).to_frame()
out.loc["Remainder", :] = out[6:].sum()
translate = {
    "EMS_NATURGAS_CO2":"Natural gas",
    "EMS_GASDIESEL_CO2":"Gas diesel",
    "EMS_MOTORBENZIN_CO2":"Gasoline",
    "EMS_OUTPUT_CO2":"Process emissions",
    "EMS_LPG_CO2":"Liquified petroleum gas",
    "EMS_FUELOLIE_CO2":"Fuel oil"
}
out = out.reset_index()
out["index"] = out["index"].replace(pd.Series(translate))
out = out.loc[(0, 1, 2, 3, 4, 5, len(out) - 1), :].rename(columns={"index":"Type", 0:"Average share"}).reset_index(drop=True)

#%% Export table
list_ = []
note = "The table shows the average emission share of various energy inputs and process emissions across all firm-years in the sample." +\
    " The type called 'Remainder' refers to all remaining energy inputs: Biodegradable waste, wood pellets, additional gas types such as biogas" +\
    " and refinery gas, general waste, coal, petroleum, coke and additional oil types."
list_.append(pytex.TexTable(out, caption="Average emission share of inputs and process emissions", note=note, label="avg_emission_share_inputs"))
pytex.write_tbls_to_latex(list_, filename="Average emission share of inputs and process emissions")

#%%
