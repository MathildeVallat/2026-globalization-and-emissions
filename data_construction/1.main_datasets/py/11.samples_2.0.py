##############################################
#         Sample Selection
##############################################


# %% 
""" Constructs estimation samples for use in other codes. """
# %%
# Insert folder name here
this_folder = "Sample_selection"
consistent = True
##########
import os
user = {"FIWY6651":"Jonathan", "ffyf6651":"August"}.get(os.getlogin().upper())
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/Offshoring/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())
sys.path.append("../../pyfuncs")
import add_instruments
import samples_funcs as sfuncs
import importlib
importlib.reload(sfuncs)

ManuEms = sal.load_sample("ManuEms.pkl")

ManuEms = ManuEms[~ManuEms.AAR.isna()].copy()
HS_digits = [2, 4, 6]
ManuEms.columns
# %% Load and create nomenclature concordances
cn6_nace = sal.load_basic_dataset("ChineseImportCompetition/hs6_NACE4_bridge")

# %% Load_country_key:
trade = "I:/workdata/706651/data/trade/"
country_key = pd.read_sas(trade + "input/land_nogle" + ".sas7bdat", encoding="iso-8859-1")
country_key["LAND_NUM"] = country_key["LAND_NUM"].astype("int")
Eastern_Europe = masterdata.country_regions("Eastern_Europe")# ["EE", "LV", "LT", "PL", "CZ", "SK", "HU", "SL", "BG", "RO", "MT", "CY"]
USetal = masterdata.country_regions("USetal") # ["US", "JP", "KR", "AU", "XO", "CA", "MX", "NZ"]
ADHPS = masterdata.country_regions("ADHPS")

# %% SIMPLE SAMPLES FOR LONG DIFFERENCES:
df = ManuEms.copy()
df = df.rename(columns={"GF_VTV":"VTV", "employment_activity_share":"LaborShare"})
df["KL_ratio"] = df["KAPITAL"].div(df["employment"])
df["emp_OMS_ratio"] = df["employment"].div(df["OMS"])
df["non_EL_GJ"] = df["TOTAL_GJ"] - df["EL_GJ"]
GJ_var = "TOTAL_GJ"
df["input_substitution"] = df["EMS_ENERGI_CO2"].div(df[GJ_var])
df["energy_efficiency"] = df["OMS"].div(df[GJ_var])
fd_vars = ["EMS_ENERGI_CO2", "EMS_ENERGI_CO2ubio", "EMS_fuels_CO2", 
    "OMS", "employment",
    "VTV", "MVRD", "XVRD", "SALGIALT", "KAPITAL", "KL_ratio", "emp_OMS_ratio", "EL_GJ", "EL_GJ_share", "GAS_GJ_share",
    "FF_GJ_share", "BIO_GJ_share", "TOTAL_GJ", "EL_GJ_int", "offshoring_allyears_NON_CN", "offshoring_allyears", "offshoring_allyears_NMS",
    "non_EL_GJ", "EMS_ENERGI_CO2_int", "EMS_fuels_CO2_int", "EMS_ENERGI_CO2_VTV_int", "EMS_ENERGI_CO2ubio_int", "EMS_ENERGI_CO2ubio_VTV_int", "input_substitution", "energy_efficiency",
    "offshoring", "offshoring_allyears", , "offshoring_2years_NON_CN", "offshoring_2years"] 

panel_vars = ["CVRNR", "AAR", "NACE2", "NACE4", "NACE3"] + fd_vars

# %%
def simple_sample(df, start_year=1999, reqs=False, print_on=False): 
    # Find main product - HS4, HS2 and secondary HS4
    df = df[df.AAR >= start_year].copy()
    # These belong to reqs 1:
    df = df[df.offshoring_allyears >= 300].copy() 
    df = df[df.employment >= 20].copy()
    df = df[df.OMS >= 100].copy()
    df = df[df.EMS_fuels_CO2 >= 1].copy()
    if print_on:
        print("Before restrictions:")
        print(sfuncs.year_ems(df))
    if reqs != False:
        for var in list(reqs.keys()):
            df[var+"_max"] = df.groupby(["CVRNR"])[var].transform("mean")
            df = df[df[var+"_max"] > reqs[var]].copy()
            if print:
                print(var +": " +str(reqs[var]))
                print(sfuncs.year_ems(df))
            df = df.drop(columns=var+"_max")   
    
    #Replace NACE2 (and NACE4 and NACE3 below) by their initial values, so firms never switch industries.
    for industry_level in ["NACE2", "NACE4"]:
        df["init"+industry_level] = df.sort_values(["CVRNR", "AAR"]).groupby("CVRNR")[industry_level].transform("first")
        df = df.drop(columns=industry_level)
        df = df.rename(columns={"init"+industry_level:industry_level})
    
    # Instruments: 
    for destination in ["USetal", "ADHPS"]:
        for origin in ["CN", "NMS"]:
            ES = sfuncs.calc_ES_instrument(origin, destination, name=origin+"_"+destination+"_WES_share")
            df = df.merge(ES, how="left", on=["NACE4", "AAR"])
            ES = sfuncs.calc_ES_instrument(origin, destination, name=origin+"_"+destination+"_WES_share_init", init_year_denom=True)
            df = df.merge(ES, how="left", on=["NACE4", "AAR"])

    # Add Offshoring instrument:
    df = add_instruments.insert_variable_as_column(df, "WES_NON_CN")
    df = df.rename(columns={"WES":"WES_NON_CN"})
    print("WES_NON_CN")
    if print_on:
        print(sfuncs.year_ems(df))

    df = add_instruments.insert_variable_as_column(df, "WES_NMS")
    df = df.rename(columns={"WES":"WES_NMS"})
    print("WES_NMS")
    if print_on:
        print(sfuncs.year_ems(df))
    df = add_instruments.insert_variable_as_column(df, "WES")
    print("WES")
    if print_on:
        print(sfuncs.year_ems(df))
    return df

# %% Choose time periods
timeperiods = [[1996, 2007], [2007, 2016]]

# %% Make positive_reqs
reqs = {"employment":1, "MVRD":1, "offshoring_allyears_NON_CN":300, "EMS_fuels_CO2":1} # Req set 1
reqs = {"employment":1, "MVRD":1, "EMS_fuels_CO2":1} # Req set 1
panel_sample = simple_sample(df[panel_vars].copy(), start_year=timeperiods[0][0], reqs=reqs, print_on=True)

# %% Add Import penetration variables at NACE4 levels:
for country in ["CN", "NMS"]:
    # Import and export flows from BACI and UHDI
    for datasource in ["", "_UHDI"]: 
        # With running denominator (market size)
        IP = sfuncs.calc_IP_share(top_var=country+"_fg_to_dk", bot_var_plus=["DK_sales", "row_to_dk"+datasource], bot_var_minus=["dk_to_row"+datasource], name=country+"_IP_running"+datasource)
        panel_sample["AAR"] = panel_sample["AAR"].astype(float)
        panel_sample["NACE4"] = panel_sample["NACE4"].astype(float)
        IP["AAR"] = IP["AAR"].astype(float)
        IP["NACE4"] = IP["NACE4"].astype(float)
        panel_sample = panel_sample.merge(IP, how="left", on=["AAR", "NACE4"])

        # With constant denominator (market size) at initial level
        IP = sfuncs.calc_IP_share(top_var=country+"_fg_to_dk", bot_var_plus=["DK_sales", "row_to_dk"+datasource], bot_var_minus=["dk_to_row"+datasource], init_year_denom=True, name=country+"_IP"+datasource)
        panel_sample["AAR"] = panel_sample["AAR"].astype(float)
        panel_sample["NACE4"] = panel_sample["NACE4"].astype(float)
        IP["AAR"] = IP["AAR"].astype(float)
        IP["NACE4"] = IP["NACE4"].astype(float)       
        panel_sample = panel_sample.merge(IP, how="left", on=["AAR", "NACE4"])

        # With only sales and imports in denominator
        IP = sfuncs.calc_IP_share(top_var=country+"_fg_to_dk", bot_var_plus=["DK_sales", "row_to_dk"+datasource], name=country+"_DK_FG_NACE4_share"+datasource)
        panel_sample["AAR"] = panel_sample["AAR"].astype(float)
        panel_sample["NACE4"] = panel_sample["NACE4"].astype(float)
        IP["AAR"] = IP["AAR"].astype(float)
        IP["NACE4"] = IP["NACE4"].astype(float)        
        panel_sample = panel_sample.merge(IP, how="left", on=["AAR", "NACE4"])

        # With constant denominator (market size) at initial level - and sales from OMS
        IP = sfuncs.calc_IP_share(top_var=country+"_fg_to_dk", bot_var_plus=["DK_sales_OMS", "row_to_dk"+datasource], bot_var_minus=["dk_to_row"+datasource], init_year_denom=True, name=country+"_IP_OMS"+datasource)
        panel_sample["AAR"] = panel_sample["AAR"].astype(float)
        panel_sample["NACE4"] = panel_sample["NACE4"].astype(float)
        IP["AAR"] = IP["AAR"].astype(float)
        IP["NACE4"] = IP["NACE4"].astype(float)        
        panel_sample = panel_sample.merge(IP, how="left", on=["AAR", "NACE4"])

        # With running denominator (market size) - and sales from OMS
        # This is the variable used in regressions:
        IP = sfuncs.calc_IP_share(top_var=country+"_fg_to_dk", bot_var_plus=["DK_sales_OMS", "row_to_dk"+datasource], bot_var_minus=["dk_to_row"+datasource], name=country+"_IP_running_OMS"+datasource, drop_IP_markets=False)
        panel_sample["AAR"] = panel_sample["AAR"].astype(float)
        panel_sample["NACE4"] = panel_sample["NACE4"].astype(float)
        IP["AAR"] = IP["AAR"].astype(float)
        IP["NACE4"] = IP["NACE4"].astype(float)        
        panel_sample = panel_sample.merge(IP, how="left", on=["AAR", "NACE4"])

    # BACI imports - minus UHDI exports:
    # With running denominator (market size)
    IP = sfuncs.calc_IP_share(top_var=country+"_fg_to_dk", bot_var_plus=["DK_sales", "row_to_dk"], bot_var_minus=["dk_to_row_UHDI"], name=country+"_IP_running_BACIm_UHDIx")
    panel_sample["AAR"] = panel_sample["AAR"].astype(float)
    panel_sample["NACE4"] = panel_sample["NACE4"].astype(float)
    IP["AAR"] = IP["AAR"].astype(float)
    IP["NACE4"] = IP["NACE4"].astype(float)
    
    panel_sample = panel_sample.merge(IP, how="left", on=["AAR", "NACE4"])

    # With constant denominator (market size) at initial level
    IP = sfuncs.calc_IP_share(top_var=country+"_fg_to_dk", bot_var_plus=["DK_sales", "row_to_dk"], bot_var_minus=["dk_to_row_UHDI"], init_year_denom=True, name=country+"_IP_BACIm_UHDIx")
    panel_sample["AAR"] = panel_sample["AAR"].astype(float)
    panel_sample["NACE4"] = panel_sample["NACE4"].astype(float)
    IP["AAR"] = IP["AAR"].astype(float)
    IP["NACE4"] = IP["NACE4"].astype(float)
    panel_sample = panel_sample.merge(IP, how="left", on=["AAR", "NACE4"])

#%% Create panel_sample:
panel_sample = panel_sample.loc[panel_sample.AAR.isin(range(timeperiods[0][0],timeperiods[-1][1]+1)), :]
panel_sample = panel_sample.groupby("CVRNR").filter(lambda x: len(x) > 1).reset_index(drop=True)

# %% Regression med output produktmix
exio_output_EI = sal.load_basic_dataset("Exiobase/average_emissionintensities_outputs.pkl")
panel_sample = panel_sample.merge(exio_output_EI, how="left", on=["CVRNR", "AAR"])

exio_output_EI_init_shares = sal.load_basic_dataset("Exiobase/average_emissionintensities_outputs_init_shares.pkl")
panel_sample = panel_sample.merge(exio_output_EI_init_shares, how="left", on=["CVRNR", "AAR"])

exio_output_EI_init_EI = sal.load_basic_dataset("Exiobase/average_emissionintensities_outputs_init_EI.pkl")
panel_sample = panel_sample.merge(exio_output_EI_init_EI, how="left", on=["CVRNR", "AAR"])

exio_input_EI = sal.load_basic_dataset("Exiobase/average_emissionintensities_inputs.pkl")
panel_sample = panel_sample.merge(exio_input_EI, how="left", on=["CVRNR", "AAR"])

exio_input_DK = sal.load_basic_dataset("Exiobase/average_emissionintensities_inputs_DK.pkl")
panel_sample = panel_sample.merge(exio_input_DK, how="left", on=["CVRNR", "AAR"])

# %%
for var in ['EMS_ENERGI_CO2_VTV_int',"EMS_ENERGI_CO2_int", "EMS_ENERGI_CO2ubio_ALL_VTV_int", "EMS_ENERGI_CO2_VTV_int"]:
    if var in fd_vars:
        fd_vars.remove(var)

# %%

def final_change(df, intensity_var, fd_vars=fd_vars):
    # Construct logs of some variables used for regressions
    df = df[df[intensity_var]>0]
    df = df[df["CN_IP_running_OMS"]>=0]
    df = df[df["CN_IP_running_OMS"]<=1]
    df = df[~df[intensity_var].isin([np.inf])]
    mechanism_vars = [f + end for end in ["", "_init_share", "_init_EI"] for f in ["AEIO_S_total", "AEIO_M_total", "AEIO_S_total_mean", "AEIO_M_total_mean"]]
    mechanism_vars = mechanism_vars + ["AEII_DK_S_total", "AEII_DK_M_total", "AEII_DK_S_total_mean", "AEII_DK_M_total_mean"] + \
                        ["AEIO_S_total_mean", "AEIO_M_total_mean", "AEII_S_total_mean", "AEII_M_total_mean"]
    other_intensity_vars = [v for v in ["EMS_ENERGI_CO2_int", "EMS_ENERGI_CO2_VTV_int", "EMS_ENERGI_CO2ubio_VTV_int", "EMS_ENERGI_CO2ubio_int", "EMS_fuels_CO2_int"] if v != intensity_var] #
    log_vars = fd_vars + ["WES", "WES_NON_CN", "WES_NMS"] + [intensity_var] + mechanism_vars + other_intensity_vars 
    for log_var in log_vars:
        df.loc[(df[log_var].replace(np.nan, 0) < 0), log_var] = 0
        df["log_" + log_var] = np.log(df[log_var].replace([0, -np.inf, np.inf], np.nan))

    # For summary purposes:
    for var in ["NACE4", "log_OMS", "log_employment", "log_EMS_ENERGI_CO2", "log_" + intensity_var] + \
               ["log_WES_NON_CN", "CN_DK_FG_NACE4_share", "CN_IP_running_OMS", "CN_USetal_WES_share"] + \
               ["log_offshoring_allyears", "log_offshoring_allyears_NON_CN"]:
        if "NMS" not in var:
            df = df.dropna(subset=[var])
            print(var+ " : " +str(len(df)))

    
    df = sfuncs.remove_singletons(df, req=2) 
    print("removed singletons: " +str(len(df)))

    split_variables = [intensity_var, "employment", "offshoring_allyears"] #"EMS_ENERGI_CO2",
    for var in split_variables:
        df = sfuncs.clever_split(df, var, groups=10, name="deci_")
        df = sfuncs.clever_split(df, var, groups=4, name="quart_")
        df = sfuncs.clever_split(df, var, groups=2, name="top_")

    splitgroups={
        "quart":range(0,4,1),
        "deci":range(0,10,1)
    }
 
    for grp, numbers in splitgroups.items():
        for val in numbers:
            #_1_quart are cleanest firms
            df["_"+str(val+1)+"_"+grp] = 0
            df.loc[df[grp+"_"+intensity_var] == val, "_"+str(val+1)+"_"+grp] = 1
            if val > 0:
                df["_"+str(val+1)+"_"+grp+"_EMS_INT"] = df["_"+str(val+1)+"_"+grp]*df[intensity_var]
                df["_"+str(val+1)+"_"+grp+"_CIP"] = df["_"+str(val+1)+"_"+grp]*df["CN_DK_FG_NACE4_share"]
                df["_"+str(val+1)+"_"+grp+"_CIP_UHDI"] = df["_"+str(val+1)+"_"+grp]*df["CN_DK_FG_NACE4_share_UHDI"]
                df["_"+str(val+1)+"_"+grp+"_CIP_OMS"] = df["_"+str(val+1)+"_"+grp]*df["CN_IP_running_OMS"]
                df["_"+str(val+1)+"_"+grp+"_WES"] = df["_"+str(val+1)+"_"+grp]*df["CN_USetal_WES_share"]
                df["_"+str(val+1)+"_"+grp+"_NMSIP"] = df["_"+str(val+1)+"_"+grp]*df["NMS_DK_FG_NACE4_share"]
                df["_"+str(val+1)+"_"+grp+"_NMSIP_UHDI"] = df["_"+str(val+1)+"_"+grp]*df["NMS_DK_FG_NACE4_share_UHDI"]
                df["_"+str(val+1)+"_"+grp+"_NMS_OMS"] = df["_"+str(val+1)+"_"+grp]*df["NMS_IP_running_OMS"]
                df["_"+str(val+1)+"_"+grp+"_NMS_WES"] = df["_"+str(val+1)+"_"+grp]*df["NMS_USetal_WES_share"]
                df["_"+str(val+1)+"_"+grp+"_OFF"] = df["_"+str(val+1)+"_"+grp]*df["log_offshoring_allyears"]
                df["_"+str(val+1)+"_"+grp+"_OFF_instrument"] = df["_"+str(val+1)+"_"+grp]*df["log_WES_NON_CN"]

    # %% Change format of some variables:
    df["NACE2"] = df["NACE2"].astype(int)
    df["NACE4"] = df["NACE4"].astype(int)

    # %% Add initial intensity for interaction terms:
    df = sfuncs.initial_var(df, "log_"+intensity_var)
    df = sfuncs.initial_var(df, "employment")
    df = sfuncs.initial_var(df, "OMS")
    return df

# %%
panel = panel_sample.copy()
panel_sample = final_change(panel.copy(), intensity_var="EMS_ENERGI_CO2_int")

# %% Create interacted variables:
labels = {}
splitgroups={
    "quart":range(1,5,1),
}

for grp, numbers in splitgroups.items():
    if grp == "quart":
        text = "Quartile"
    elif grp == "deci":
        text = "Decile"
    for val in numbers:
        labels["_"+str(val)+"_"+grp+"_CIP_OMS"] = "$\\text{ImpPen}^{CN\\rightarrow DK}$ $\\times$ "+  str(val)+". "+text+" of CO2 Int." 
        labels["_"+str(val)+"_"+grp+"_CIP"] = "$\\text{ImpPen}^{CN\\rightarrow DK}$ $\\times$ "+  str(val)+". "+text+" of CO2 Int." 
        labels["_"+str(val)+"_"+grp+"_CIP_UHDI"] = "$\\text{ImpPen}^{CN\\rightarrow DK}$ $\\times$ "+  str(val)+". "+text+" of CO2 Int." 
        labels["_"+str(val)+"_"+grp+"_WES"] = "$\\text{CES}^{CN\\rightarrow OC}$ $\\times$ "+ str(val)+". "+text+" of CO2 Int."  
        labels["_"+str(val)+"_"+grp+"_EMS_INT"] = "log CO2 Int. $\\times$ "+ str(val)+". "+text+" of CO2 Int."
        labels["_"+str(val)+"_"+grp+"_NMS_OMS"] = "$\\text{ImpPen}^{NMS\\rightarrow DK}$ $\\times$ "+  str(val)+". "+text+" of CO2 Int." 
        labels["_"+str(val)+"_"+grp+"_NMSIP"] = "$\\text{ImpPen}^{NMS\\rightarrow DK}$ $\\times$ "+  str(val)+". "+text+" of CO2 Int." 
        labels["_"+str(val)+"_"+grp+"_NMS_WES"] = "$\\text{NMS ES}^{NMS\\rightarrow OC}$ $\\times$ "+ str(val)+". "+text+" of CO2 Int."  
        labels["_"+str(val)+"_"+grp+"_OFF"] = "log Offshoring $\\times$ "+ str(val)+". "+text+" of CO2 Int."
        labels["_"+str(val)+"_"+grp+"_OFF_instrument"] = "log WES $\\times$ "+ str(val)+". "+text+" of CO2 Int."

# %% Check that no variables are inifinite
panel_sample.replace([np.inf, -np.inf], np.nan, inplace=True)
# %%
name = "main"
sal.save(panel_sample, name +".dta", labels=labels)
sal.save(panel_sample, name +".pkl")
#%%