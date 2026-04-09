##############################################
#               Energi
##############################################




"""
This code loads the FUEL data and investigates which fuels are important for CO2 emissions.
    Alternatively one could investigate which fuels are important (large fraction) with respect to total fuel use (GJ)
"""

# %% Import packages
# Insert folder name here
this_folder = "ENERGI"
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())
STATS = sal.initialize_STATS()

starttime = datetime.datetime.now()

#STATS object
pd.set_option("max_colwidth", 800)
STATS = sal.initialize_STATS()
list_of_textables = []


# Load data

NR117_names = masterdata.NR117_names()
# %% Section 1.1 Load aggregated emission matrices and prepare for comparison with firmdata
ems_agg = pd.DataFrame()
for year in [1995, 1996, 1997, 1999, 2001, 2003, 2005, 2007, 2009, 2012, 2014, 2016]:
    ems_agg_year = pd.read_csv(os.getcwd()+"/../summary_stats/"+"CO2_matrices_agg_"+ str(year)+".csv")
    ems_agg_year["ENERGI"] = ems_agg_year.iloc[:, 1:].sum(axis = 1)
    ems_agg_year["year"] = year
    ems_agg = ems_agg.append(ems_agg_year)

# %% 
# Create total emissions variable
ems_agg.reset_index(inplace=True, drop=True)
ems_agg["NR117"] = ems_agg["NR117"].astype(int)
ems_agg = ems_agg[ems_agg["NR117"].apply(lambda x: True if (x >= 100000) and (x <= 330000) else False)].reset_index(drop=True)
ems_agg[["NR117", "year"]].groupby("NR117").count()
ems_agg = ems_agg.rename(columns = {"OUTPUT_EMIS":"OUTPUT"})

# %% Section 1.1.2 Load aggregated energy matrices and prepare for comparison with firmdata
energy_agg = pd.DataFrame()
for year in [1995, 1996, 1997, 1999, 2001, 2003, 2005, 2007, 2009, 2012, 2014, 2016]:
    energy_agg_year = pd.read_csv(os.getcwd()+"/../intermediate_data/"+"energy_"+ str(year)+".csv")
    energy_agg_year["Total"] = energy_agg_year.iloc[:, 1:].sum(axis = 1)
    energy_agg_year["year"] = year
    energy_agg = energy_agg.append(energy_agg_year)

# Create total energy-use variable
energy_agg.reset_index(inplace=True, drop=True)
energy_agg["NR117"] = energy_agg["NR117"].astype(int)
energy_agg = energy_agg[energy_agg["NR117"].apply(lambda x: True if (x >= 100000) and (x <= 330000) else False)].reset_index(drop=True)

# %% Section 1.2: Load firmdata: FUEL, and prepare for descriptive analysis
# Load column names of dataset:
FUELS = sal.load_basic_dataset("ENERGI/ENERGI")
column_names = FUELS.columns.tolist()

# Select columns that start with EMS and ends with CO2:
def EMS_x_CO2(element):
    if element[0:3] == "EMS":
        return element[-3:] == "CO2"
    return False

def fuels_list(element):
    if element[-2:] == "GJ":
        return element[-3:] == "CO2"
    return False

FUELS[['RAFFINADERIGAS', 'RAFFINADERIGAS_GJ']].describe()

EMS_CO2_cols = list(filter(EMS_x_CO2, column_names))
EMS_CO2_cols.remove("EMS_fuels_CO2")
# %%
energy_list = [ele[4:-4] for ele in EMS_CO2_cols]
energy_list.remove("OUTPUT")
energy_list.remove("ENERGI")
energy_cols = [ele + "_GJ" for ele in energy_list]
usecols = ["CVRNR", "AAR", "BESK", "NR117", "GF_GR127_DB07", "GF_BRANCHE_07"] + EMS_CO2_cols + energy_cols

#%% Delete unused columns:
FUELS = FUELS[usecols]
del usecols

# %%
FUELS = FUELS.rename(columns = {"AAR":"year"})

translate_names = {}

fuelems_list = []
for col_name in EMS_CO2_cols:
    new_name = col_name[4:-4]
    fuelems_list.append(new_name)
    translate_names[col_name] = new_name + "_micro"

FUELS = FUELS.rename(columns = translate_names)

# #Note that for two years, we do not have micro observations from industry 15
FUELS = FUELS[~FUELS.NR117.isna()]
FUELS["NR117"] = FUELS.NR117.astype(int)
FUELS = FUELS[FUELS["NR117"].apply(lambda x: True if (x >= 100000) and (x < 340000) else False)].reset_index(drop=True)

# %% Count number of firms before aggregating
FUELS_count = FUELS[["year", "NR117", "CVRNR"]].groupby(["year", "NR117"]).count()
FUELS_count_table = dsfuncs.group_var_time(df=FUELS_count.reset_index(["year", "NR117"]), group="NR117", var="CVRNR", time_var="year", total_row=True)
FUELS_count_table[FUELS_count_table < 6] = "X"
FUELS_count_table["NR117"] = FUELS_count_table["NR117"].map(NR117_names)
sal.save(df=FUELS_count_table, filename="ENERGI_count.xlsx")


too_few_obs = FUELS_count_table[FUELS_count_table == "X"]
# %% Aggregate to combine with emission matrices:
FUELS = FUELS.groupby(["year", "NR117"]).sum().reset_index()
FUELS = FUELS.drop(columns = ["CVRNR", "BESK"])

# %% Merge aggregated firm emissions from fuel, on emission matrice
FUELS = ems_agg.merge(FUELS, on = ["year", "NR117"], how="left")
FUELS = FUELS.merge(energy_agg, on=["year", "NR117"], how="left", suffixes=("","_energy_total"))
FUELSaggyear = FUELS.copy().groupby("NR117").sum().reset_index()
FUELS.columns
FUELS[["ENERGI", "ENERGI_micro"]]
fuelems_list_micro = [fuel_ele + "_micro" for fuel_ele in fuelems_list]
fuelems_list_micro_share = [fuel_ele + "_micro_share" for fuel_ele in fuelems_list]

for fuel in fuelems_list_micro:
    FUELS[fuel+"_share"] = FUELS[fuel]/FUELS["ENERGI_micro"]*100

fuelems_list_matrix_share = [fuel_ele + "_matrix_share" for fuel_ele in fuelems_list]
for fuel in fuelems_list:
    FUELS[fuel+"_matrix_share"] = FUELS[fuel+"_micro"]/FUELS[fuel]*100

energy_list_share = [ele + "_energy_share" for ele in energy_list]
for ele in energy_list:
    FUELS[ele+"_energy_share"] = FUELS[ele+"_GJ"]/FUELS[ele+"_energy_total"]*100

# %% # Create table with industry as rows, years as columns and CO2FUEL in cells
for var in fuelems_list_micro+fuelems_list_micro_share+fuelems_list_matrix_share+energy_list_share:
    table = dsfuncs.group_var_time(df=FUELS, group="NR117", var=var, time_var="year")
    table.update(too_few_obs)
    table["NR117"] = table["NR117"].map(NR117_names)
    sal.save(df=table, filename=var+".xlsx")

# %% Create without year dimension
for fuel in fuelems_list:
    FUELSaggyear[fuel+"_matrix_share"] = FUELSaggyear[fuel+"_micro"]/FUELSaggyear[fuel]*100

for ele in energy_list:
    FUELSaggyear[ele+"_energy_share"] = FUELSaggyear[ele+"_GJ"]/FUELSaggyear[ele+"_energy_total"]*100

FUELSaggyear[["NR117"]+fuelems_list_matrix_share+energy_list_share]
industry_and_fuels_total = dsfuncs.sumstats_var_time(df=FUELSaggyear, vars_to_report=fuelems_list_matrix_share, time_var="NR117", agg_stat="sum").round(2)
sal.save(df=industry_and_fuels_total, filename="industry_and_fuels_total.xlsx")

industry_and_energy_total = dsfuncs.sumstats_var_time(df=FUELSaggyear, vars_to_report=energy_list_share, time_var="NR117", agg_stat="sum").round(2)
sal.save(df=industry_and_energy_total, filename="industry_and_energy_total.xlsx")

# %% Create table with year as row, fuel as col, and one table for each industry and all.
def year_pol_tables(df, vars_to_report, name, energy_list=energy_list, grp="NR117", translate_names=True):
    dff = df.copy()
    for industry in list(df[grp].unique()):
        table = dsfuncs.sumstats_var_time(df=dff[dff[grp] == industry], vars_to_report=vars_to_report, time_var="year", agg_stat="sum").round(0)
        if translate_names:
            table.columns = ["year"]+energy_list
        new_row = table.mean(axis=0).round(2)
        new_row.year = "Mean"
        table = table.append(new_row, ignore_index=True)
        sal.save(df=table, filename=str(industry)+"_"+name+".xlsx")
        # Include dict here and print dict[industry] if we wish to change names
    table = dsfuncs.sumstats_var_time(df=dff.groupby("year").sum().reset_index(), vars_to_report=vars_to_report, time_var="year", agg_stat="sum").round(0)
    if translate_names:
        table.columns = ["year"]+energy_list
    new_row = table.mean(axis=0).round(2)
    new_row.year = "Mean"
    table = table.append(new_row, ignore_index=True)
    sal.save(df=table, filename="ALL_"+name+".xlsx")

# %% Create all the tables
vars_to_report = [ele[0:-3] + "_energy_total" for ele in energy_cols]
year_pol_tables(df=FUELS, vars_to_report=vars_to_report, name="energy")

year_pol_tables(df=FUELS, vars_to_report=energy_cols, name="energy_micro")
year_pol_tables(df=FUELS, vars_to_report=fuelems_list, name="ems_matrix", translate_names=False)
year_pol_tables(df=FUELS, vars_to_report=fuelems_list_micro, name="ems_micro", translate_names=False)


# %%