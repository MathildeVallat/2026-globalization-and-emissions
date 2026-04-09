################
#  FIGURE D3
################




# %%Packages:
this_folder = "Descriptive/Imports"
##########
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/Offshoring/" + this_folder + "/code")
exec(open("../../../../pyfuncs/packages.py").read())
sys.path.append("I:/Workdata/706651/data/firm/code")
import firm_funcs
listoftextbls = []
STATS = sal.initialize_STATS()

#%% Figure based on StatBank emissions and production index
#Calculate time series for the aggregate offshoring flows for all firms in the population:
O = sal.load_basic_dataset("Offshoring/offshoring")
IMPORT_flows = sal.load_basic_dataset("Offshoring/imports_product_country.pkl")
assert len(O[O["CVRNR"].isin(list(IMPORT_flows.CVRNR.unique()))].CVRNR.unique()) == len(O.CVRNR.unique()), \
        "Not all CVRNRs in O are in Imports"
assert O[O["CVRNR"].isin(list(IMPORT_flows.CVRNR.unique()))].offshoring.sum() == O.offshoring.sum(), \
        "The amount of offshoring for firms in O is not equal to their offshoring in imports"
    
# %% Drop specific flows:
countries_to_drop = ["QU", "QV", "QW", "QX", "QY", "QZ"]
IMPORT_flows = IMPORT_flows[~IMPORT_flows.country.isin(countries_to_drop)]

# %% Create D_offshoring_allyears from all_products
all_products = sal.load_basic_dataset("Offshoring/all_products.pkl")
IMPORT_flows["hs4"] = IMPORT_flows["hs6"].apply(lambda x: x[0:4])
IMPORT_flows = IMPORT_flows.merge(
    all_products[["CVRNR", "hs4"]].drop_duplicates(),
    how="left", on=["CVRNR", "hs4"], indicator="D_offshoring_allyears"
)
IMPORT_flows["D_offshoring_allyears"] = IMPORT_flows["D_offshoring_allyears"] == "both"
# %% Load firm on to remove firms with less than 20 employees and determine manufacturing firms. 
firm_cols = ["AAR", "CVRNR", "NACE2", "employment"]
FIRM_info = pd.DataFrame(columns=firm_cols)
for i, year in enumerate(range(1999, 2016+1)):
    print("Year is " + str(year))
    FIRM_info_year = firm_funcs.load_firm_data(year, ["AAR", "CVRNR", "NACE2", "employment"])
    FIRM_info = pd.concat([FIRM_info_year, FIRM_info], ignore_index=True, sort=True)

# %% Merge FIRM info on imports
IMPORT_flows = IMPORT_flows.merge(FIRM_info, how="left", on=["AAR", "CVRNR"])

# %% Determine if a flow is by a manufacturing firm
IMPORT_flows["MFG"] = 0
IMPORT_flows.loc[(IMPORT_flows.NACE2 >= 10) & (IMPORT_flows.NACE2 <= 33), "MFG"] = 1
IMPORT_flows["import"].fillna(value=0, inplace=True)

#%% Create total imports
IMPORT = IMPORT_flows[["AAR", "import", "country"]].groupby(["AAR"]).sum().reset_index()
# Add imports by manufacturing firms
IMPORT_MFG = IMPORT_flows[(IMPORT_flows["MFG"] == 1)][["AAR", "import", "country"]].groupby(["AAR"]).sum().reset_index()[["AAR", "import"]].rename(columns={"import":"import_MFG"})
IMPORT = IMPORT.merge(IMPORT_MFG, how="left", on=["AAR"])

# %% Select offshoring var
offshore_var = "D_offshoring_allyears"
# Add offshoring by manufacturing firms
OFFSHORING = IMPORT_flows[(IMPORT_flows[offshore_var]) & (IMPORT_flows["MFG"] == 1)][["AAR", "import", "country"]].groupby(["AAR"]).sum().reset_index()[["AAR", "import"]].rename(columns={"import":"off_MFG"})
IMPORT = IMPORT.merge(OFFSHORING, how="left", on=["AAR"])
IMPORT_flows[(IMPORT_flows[offshore_var]) & (IMPORT_flows["MFG"] == 1)][["AAR", "import", "country"]].sort_values("import")
# Add new measures by combining other columns:
IMPORT["import_FG"] = IMPORT["import"] - IMPORT["import_MFG"]
IMPORT["rm_MFG"] = IMPORT["import_MFG"] - IMPORT["off_MFG"]

# %% Investigate which countries are important for offshoring. 
OFFSHORE_flows_MFG = IMPORT_flows[(IMPORT_flows[offshore_var]) & (IMPORT_flows["MFG"] == 1)][["AAR", "import", "country"]].groupby(["country", "AAR"]).sum().reset_index().copy()
OFFSHORE_flows_MFG.rename(columns={"import":"offshoring"}, inplace=True)
OFFSHORE_flows_MFG["share_offshoring"] = OFFSHORE_flows_MFG["offshoring"] / OFFSHORE_flows_MFG.groupby("AAR")["offshoring"].transform("sum")*100
OFFSHORE_flows_MFG[OFFSHORE_flows_MFG["AAR"] == 1999]["offshoring"].sum()
OFFSHORE_flows_MFG[OFFSHORE_flows_MFG["AAR"] == 2000].sort_values("offshoring").tail(15)
OFFSHORE_flows_MFG = OFFSHORE_flows_MFG.merge(IMPORT_flows[IMPORT_flows["MFG"] == 1][["AAR", "import", "country"]].groupby(["country", "AAR"]).sum().reset_index().copy(), how="left", on=["AAR", "country"])
  
# %%
country_groups = {
    "China":["CN"],
    "East Europe":["EE", "LV", "LT", "PL", "CZ", "SK", "HU", "SL", "BG", "RO", "MT", "CY"], 
    "EU-15": ["FR", "NL", "DE", "IT", "GR", "PT", "ES", "BE", "LU", "SE", "FI", "AT", "GB", "IE"] 
}

# %% Create country specific imports or offshoring
def imp_group(country_dict={"all":["all"]}, data=IMPORT_flows, prod="all_prod", imp_type="all_types", large_df=IMPORT):
    df = data.copy()
    col_suffix = ""
    if prod == "MFG":
        df = df[df["MFG"] == 1].copy()
        col_suffix = col_suffix + "_MFG"
    elif prod == "FG":
        df = df[df["MFG"] == 0].copy()
        col_suffix = col_suffix + "_FG"
        
    if imp_type == "OFF":
        df = df[df[offshore_var]].copy()
        col_suffix = col_suffix + "_OFF"
    elif imp_type == "RM":
        df = df[df[offshore_var] == False].copy()
        col_suffix = col_suffix + "_RM"

    dff = pd.DataFrame(df.AAR.unique(), columns = ["AAR"])
    for grp in list(country_dict.keys()):
        if grp != "all":
            df_country = df[df["country"].isin(country_dict[grp])].copy()
        else:
            df_country = df.copy()
        df_country = df_country[["AAR", "import"]].groupby(["AAR"]).sum().reset_index().rename(columns={"import":grp+col_suffix})
        dff = dff.merge(df_country, how="left", on="AAR")
    large_df = large_df.merge(dff, how="left", on="AAR")
    return large_df

# %%
IMPORT = imp_group(country_dict=country_groups, prod="FG", large_df=IMPORT)
IMPORT = imp_group(country_dict=country_groups, prod="MFG", large_df=IMPORT)
IMPORT = imp_group(country_dict=country_groups, prod="MFG", imp_type="OFF", large_df=IMPORT)
IMPORT = imp_group(prod="MFG", imp_type="OFF", large_df=IMPORT)

#%% Define deflator func
CPI = statbank.PRIS112().to_dict()
def deflate(value, year):
    deflator = CPI[year]
    return value*100/deflator

# %% Load and merge official statistics, plot in figures. 
sb_import = pd.read_csv(os.getcwd()+"//..//input//SB_DKTEC1_miodkk.csv", sep=";")
sb_import = sb_import.loc[0:1]
sb_import = sb_import.set_index("Unnamed: 0").transpose().reset_index()
SB_import = sb_import.rename(columns={"index":"AAR", "INDUSTRI (C)": "SB_import_MFG", "ALLE BRANCHER": "SB_import_ALL"})[["AAR", "SB_import_MFG", "SB_import_ALL"]].copy()
SB_import = SB_import.apply(pd.to_numeric)
SB_import[["SB_import_MFG", "SB_import_ALL"]] = SB_import[["SB_import_MFG", "SB_import_ALL"]].apply(lambda x: x*1000) 
for col in ["SB_import_MFG", "SB_import_ALL"]:
    SB_import[col] = SB_import.apply(lambda x: deflate(x[col], x["AAR"]), axis=1)
IMPORT = IMPORT.merge(SB_import, how="left", on="AAR")
   
# %% Load a different dataset from statbank:
sb_import = pd.read_excel(os.getcwd()+"//..//input//SB_UHV3.xlsx", skiprows=2, index_col=[1, 2], encoding="utf-8")
sb_import = sb_import.transpose().iloc[1:]
sb_import.columns = sb_import.columns.map("".join)
sb_import = sb_import.reset_index().rename(columns={"index":"AAR"})
sb_import = sb_import.apply(pd.to_numeric)
sb_import[["LANDE I ALTI ALT","LANDE I ALTFinal goods", "KinaFinal goods"]] = sb_import[["LANDE I ALTI ALT","LANDE I ALTFinal goods", "KinaFinal goods"]].apply(lambda x: x*1000) 
for col in ["LANDE I ALTI ALT", "KinaFinal goods"]:
    sb_import[col] = sb_import.apply(lambda x: deflate(x[col], x["AAR"]), axis=1)
IMPORT = IMPORT.merge(sb_import, how = "left", on="AAR")

# %% Names for figure legend
fig_total_imports = {
    "import": "Total import",
    "LANDE I ALTI ALT":"Total import - SB",
    "import_MFG":"Imports by manufacturing firms",
    "SB_import_MFG":"Imports by manufacturing firms - StatBank"
}

fig_mfg_imports = {
    "import_MFG":"Imports by manufacturing firms",
    "off_MFG":"Offshoring",
    "rm_MFG":"Import of raw materials"                    
}

fig_FG_country = {
    "import_FG": "Import of final goods",
    "China_FG": "Import of final goods from China",
    "EU-15_FG": "Import of final goods from EU-15",
    "East Europe_FG": "Import of final goods from Eastern Europe"
}

fig_off_country = {
    "off_MFG": "Offshoring",
    "China_MFG_OFF": "Offshoring from China",
    "EU-15_MFG_OFF": "Offshoring from EU-15",
    "East Europe_MFG_OFF": "Offshoring from Eastern Europe",
}

# %% Begin figure drawing
listofTexFigures = []
colors = figures.colors()

#%% Draw figure:
def draw_fig(fig_dict, caption="", df=IMPORT, note=""):
    fig = figures.initialize()
    ax = figures.get_axes(fig)
    i = 0
    for i, col in enumerate(fig_dict.keys()):
        label = fig_dict[col]
        ax.plot("AAR", col, data=df[["AAR", col]], marker='o', color=colors[i], label=label)
    figures.add_legend(ax)
    ax.spines["right"].set_visible(False)
    ax.spines["top"].set_visible(False)
    figures.standard_format(ax=ax, translate={"ylabel":"1000 DKK"}, x_ticks="Yearly")
    listofTexFigures.append(pytex.TexFigure(fig, caption=caption, note=note, label=list(fig_dict.keys())[1]))

draw_fig(fig_dict=fig_total_imports, caption="Aggregate Imports")
draw_fig(fig_dict=fig_mfg_imports, caption="Manufacturing Imports")
draw_fig(fig_dict=fig_FG_country, caption="Final goods imports")
draw_fig(fig_dict=fig_off_country, caption="Offshoring")

#%% From aggregate emissions over time
colors = figures.colors()
listofTexTables = []
CO2_var = "EMS_ENERGI_CO2"

#%% Figure based on StatBank emissions and production index
#Restrict the years:
start_year = 1996
end_year = 2016
baseyear = 1996
SB_CO2 = statbank.MRU1_CO2_incl_biomass()
#Time series for manufacturing only
SB_CO2 = SB_CO2[SB_CO2.NACE2.isin(list(range(10, 33+1)))][["AAR", "CO2 StatBank"]].groupby("AAR").sum()["CO2 StatBank"].loc[start_year:end_year]
SB_CO2 = (SB_CO2 / SB_CO2[baseyear] * 100).reset_index()
#Calculate time series for the aggregate offshoring flows for all firms in the population:
ManuEms = sal.load_sample("ManuEms")

#%% Offshoring
offshoring = ManuEms.groupby("AAR")["offshoring_allyears"].sum()
#Make the offshoring series index with base year 1995:
offshoring_idx = (offshoring / offshoring[baseyear] * 100).reset_index()
offshoring_idx = offshoring_idx[offshoring_idx.AAR.between(start_year, end_year)]

#%% Sales
sales = ManuEms.groupby("AAR")["OMS"].sum()
sales_idx = (sales / sales[baseyear] * 100).reset_index()
sales_idx = sales_idx[sales_idx.AAR.between(start_year, end_year)]

#%% Value added
vtv = ManuEms.groupby("AAR")["GF_VTV"].sum()
vtv_idx = (vtv / vtv[baseyear] * 100).reset_index()
vtv_idx = vtv_idx[vtv_idx.AAR.between(start_year, end_year)]

#%% Chinese imports of final goods
china_FG = IMPORT[IMPORT["AAR"] > 1995][["AAR", "China_FG"]].copy()
china_FG["China_FG_idx"] = china_FG["China_FG"]/float(china_FG[china_FG.AAR == 1996]["China_FG"])*100
china_FG = china_FG.drop(columns=["China_FG"])

#%% Calculate percentage changes from start to finish
for df, name in [(SB_CO2, "SB_CO2"), (offshoring_idx, "Offshoring_idx"), (sales_idx, "sales_idx"), (china_FG, "China_fg_idx")]:
    df = df.set_index("AAR")[df.columns[1]]
    val = (df[end_year] - df[start_year])/df[start_year] * 100
    text = "Percentage change, " + str(start_year) + "-" + str(end_year) + ": " + name
    STATS = sal.add_row_to_STATS(STATS, [text, val])

pytex.write_tbls_to_latex([pytex.TexTable(STATS, "STATS")], "STATS for aggregate emissions DST")

#%% Draw figure:
fig = figures.initialize(additional_figsize=1)
translate = {
    "CO2 StatBank":r"CO$_2$ emissions",
    "ProductionIdx":"Production quantity",
    "ylabel":"Sales, offshoring, emissions \nand final goods indices (1996 = 100)",
    "ylabel_secondary":r"Emissions of CO$_2$, million tons",
    "title":"", #"Production, offshoring and emissions, manufacturing (" + str(start_year) + " - " + str(end_year) + ")",
    "offshoring_allyears":"Offshoring",
    "OMS":"Sales",
    "China_FG_idx":"Import of Chinese\n final goods",
    "GF_VTV":"Value added"
}
ax = figures.get_axes(fig)
for i, df in enumerate([sales_idx, offshoring_idx, SB_CO2, china_FG]):
    col = df.columns[1]
    ax.plot(df.columns[0], col, data=df, label=translate[col], color=colors[i], marker='o', lw=2)
ax.set_ylim([0, ax.get_ylim()[1]])
figures.add_legend(ax, coords=(0.02, 0.67), scaler=0.65)
figures.standard_format(ax=ax, translate=translate, x_ticks=range(1996, 2016+2, 2))
cap = "Sales, offshoring and emissions in Danish manufacturing and imports of Chinese final goods"
note = "The figure shows aggregate emissions reported from Statistics Denmark " + \
    "as well as offshoring, production and imports of final goods from China calculated from firm-level data. " + \
    "The micro data consists of observations on all Danish manufacturing firms with 20 or more employees. " + \
    "All monetary variables are deflated to year 2015. " \
    "Offshoring measures the imports of products that firms could likely have produced themselves. " + \
    "Final goods are imports by non-manufacturing firms. "+ \
    "The emission index is calculated based on the aggregate domestic emissions from manufacturing including biomass."

listofTexFigures.append(pytex.TexFigure(fig, caption=cap, note=note, label="StatBank_ProdIndex_vs_Emissions"))
pytex.write_figs_to_latex(listofTexFigures, "Emissions for StatBank and production indices")

# %%

