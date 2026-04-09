################
#  TABLE A1
################


# We look at the usual statistics such as mean, median etc. but also the share of the largest polluters for various outcomes.
# Creates summary statistics for sample versus population. Both of these have employment>=20 and are manufacturing. """
# %%Packages:
this_folder = "Descriptive/Emitters_versus_population"
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/Offshoring/" + this_folder + "/code")
exec(open("../../../../pyfuncs/packages.py").read())

# %% Load firm panel and remove unused variables
# Select variables to keep
firm_vars = ["CVRNR", "AAR", "NACE2"] # These variables are used to "group" firms 
pol_list = ["EMS_ENERGI_CO2"]
activity_vars = ["VTV", "employment", "OMS", "MVRD"] # These variables are used to examine the size of polluting firms
keep = firm_vars + activity_vars

# %% Load ManuEms
ManuEms = sal.load_sample("ManuEms").rename(columns={"GF_VTV":"VTV"})
totals = ManuEms.groupby("AAR")[activity_vars].sum().reset_index()

# %% Create dict with sectors and their respective NACE2 groupings:
sectors = {}
sectors["Manufacturing"] = list(range(10, 33+1))

# %% Select years to work on
start_year = 1996
end_year = 2016
selected_years = list(range(start_year, end_year + 1))

# %% Create dict with balanced and unbalanced panel:
DATA = {}
DATA["main"] = sal.load_sample("main")

# %% Define total as all firms 
TOTAL = ["ALL"] 

# %%
import warnings 
warnings.filterwarnings("ignore", category=PendingDeprecationWarning)
SB_CO2 = statbank.MRU1_CO2_incl_biomass()
SB_CO2 = SB_CO2[SB_CO2.loc[:, "NACE2"].isin(sectors["Manufacturing"])].groupby("AAR")["CO2 StatBank"].sum()

# %% Functions that create tables 
def topshare(df, pol, tot, large_firm_number=10, use_all=True, SB_CO2=SB_CO2):
    """ Create table based on input df, pollutant and total """
    table = pd.DataFrame(columns=["AAR", "N", "Emissions"] + activity_vars + [pol])
    for _, ele in enumerate(df.AAR.unique()):
        print("Year is " + str(ele) + ".")
        df_year = df[(df["AAR"] == ele) & (~df[pol].isnull()) & (df[pol] > 0)].sort_values(pol).copy()   
        total_ems = SB_CO2[ele]
        if total_ems > 0:
            row_dict = {"AAR": ele, "N": len(df_year), "Emissions": round(total_ems, 0)} 
            if use_all:
                large_firm_number = len(df_year)
            # Calculate relevant metrics and store in dict:
            row_dict[pol] = round(100*df_year.tail(large_firm_number)[pol].sum()/total_ems, 2)  
            if tot == "ALL":
                for z in activity_vars:
                    # Calc top 5 emitters shares of activity vars
                    if (df_year[z].dropna() != 0).sum() < 10:
                        row_dict[z] = "Missing val." #Essentially we treat zero as missing and look if we have less than 5 obs.
                    elif (len(df_year.tail(large_firm_number)[z].dropna()) != large_firm_number) and (not use_all): #If one is missing, write "Missing val." (for T5 only)
                        row_dict[z] = "Missing val."
                    elif df_year.tail(large_firm_number)[z].abs().sort_values().tail(2).abs().sum()/(df_year.tail(large_firm_number)[z].abs().sum()) > 0.85:
                        row_dict[z] = "Dominating obs."
                    else:
                        if tot == "POLLUTING":
                            row_dict[z] = round(100*df_year.tail(large_firm_number)[z].sum() / df_year[z].sum(), 2)
                        elif tot == "ALL":
                            total_z = float(totals[totals.AAR == int(ele)][z])
                            row_dict[z] = round(100*df_year.tail(large_firm_number)[z].sum()/total_z, 2)
            else:
                print("Error with total metric")
                print(pol + tot)
            table = table.append(row_dict, ignore_index=True)
    
    #Rename
    for name in table.columns:
        if name not in ["AAR", "N", "Emissions"]:
            table.rename({name:" % " +" of " + masterdata.translate_var(name)}, axis="columns", inplace=True)
    
    return table
# %% Define years
ENERGI_years = [1996, 1997, 1999, 2001, 2003, 2005, 2007, 2009, 2012, 2014, 2016]

# %% Use functions to save tables for all firms:
SUM_TABLES = {}
ListofTexTables = []
for data_key in DATA:
    data = DATA[data_key]
    if data["NACE2"].dtype != "int32":
        data["NACE2"] = data["NACE2"].astype(int)
    df = data[data["NACE2"].isin(sectors["Manufacturing"])].copy()
    # Create summary tables for each pollutant:
    for pol in pol_list:
        tot = "ALL"
        SUM_TABLES[data_key + pol + tot] = topshare(df, pol, tot, use_all=True).rename({"AAR":"Year"}, axis="columns")
        caption = "Share of Economic Activity in Sample"
        #Construct the note
        note = "This table considers firms in manufacturing"
        note = note + " and compares firm characteristics for the firms in the regression sample with " + \
                "the entire population of manufacturing firms. The table only includes firms with 20 or more employees (except for aggregate emissions, see below). " + \
                "The table reports how large a share of e.g. employment sample firms account for. The total emissions reported here are " + \
                "the aggregate manufacturing emissions including biomass as reported by Statistics Denmark. "
        for i, years in enumerate(["ENERGI years"]):
            if years == "All years":
                tbl = SUM_TABLES[data_key + pol + tot]
            elif years == "ENERGI years":
                tbl = SUM_TABLES[data_key + pol + tot][SUM_TABLES[data_key + pol + tot].Year.isin(ENERGI_years)]
            if data_key == "main":
                label = "EF_vs_pop"
            else:
                label = None
            #Add table to the list
            ListofTexTables.append(pytex.TexTable(tbl.copy(), caption, note=note, label=label))
            if data_key == "main":
                yearavg = tbl[[col for col in tbl.columns if col not in ["Year", "N"]]].apply("mean").to_frame().transpose()
                label = "EF_vs_pop" + "_yearmean"
                note = note + " Each cell reports an across-year average."
                yearavg.rename(columns={"Emissions":"Annual Emissions"}, inplace=True)
                ListofTexTables.append(pytex.TexTable(yearavg, caption=caption, note=note, label=label))

pytex.write_tbls_to_latex(ListofTexTables, "Firm characeristics of sample and population")

#%% TOP EMITTERS
SUM_TABLES = {}
ListofT5Tables = []
for data_key in DATA:
    df = data[data["NACE2"].isin(sectors["Manufacturing"])].copy() 
    # Create summary tables for each pollutant:
    for pol in pol_list:
        tot = "ALL"
        SUM_TABLES[data_key + pol + tot] = topshare(df, pol, tot, use_all=False).rename({"AAR":"Year"}, axis="columns")
        caption = masterdata.translate_var(pol, first_letter_capitalized=True) + " in manufacturing" + ": Firm characteristics of the top ten emitters vs. the entire population of firms"
        #Construct note
        note = "This table considers firms in manufacturing (NACE2 industries 10-33)"
        note = note + " and compares the firm characteristics for the top ten polluting firms, 'T10', with the entire population of firms. " + \
            "The column 'Emissions' states the aggregate emissions from manufacturing excluding biomass as reported from Statistics Denmark. " + \
            "Accordingly, the last column states the fraction that the top ten emitters constitute of these aggregate emissions. " + \
            "The number in a specific cell reports e.g. the percentage of total turnover located in the top ten emitters. " + \
            "N refers to the total number of emitters, 'VA' refers to value-added and 'emp.' refers to employment.\n" + \
            "If a cell reports 'Dominating obs.' it means two observations account for more than 85 per cent of that cell's value " + \
            "and so we do not report that value to ensure no individual firm can be identified."
        for i, years in enumerate(["All years", "ENERGI years"]):
            if years == "All years": 
                tbl = SUM_TABLES[data_key + pol + tot]
            elif years == "ENERGI years":
                tbl = SUM_TABLES[data_key + pol + tot][SUM_TABLES[data_key + pol + tot].Year.isin(ENERGI_years)]
            if data_key == "main":
                label = "T10_vs_pop"
            else:
                label = None
            #Add table to the list
            ListofT5Tables.append(pytex.TexTable(tbl, caption, note=note, label=label))

pytex.write_tbls_to_latex(ListofT5Tables, "Firm characteristics of the top five emitters relative to the entire population")

#%%


