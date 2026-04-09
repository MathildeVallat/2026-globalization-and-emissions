################
#  FIGURE 1
################



# %% Setup 
# Insert folder name here
this_folder = "Descriptive/Heterogeneity"
##########
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/Offshoring/" + this_folder + "/code")
exec(open("../../../../pyfuncs/packages.py").read())
sys.path.append("../../../pyfuncs")
colors = figures.colors()
from matplotlib.lines import Line2D
from matplotlib import ticker
STATS = sal.initialize_STATS()
listofTexTables = []
CO2_var = "EMS_ENERGI_CO2"


#%% Load firm emission data
#Declare columns
keep_cols = ["CVRNR", "AAR", "NACE2", "NACE3", "NACE4", "EMS_fuels_CO2",\
             CO2_var, CO2_var + "_int", "GF_VTV", "employment", "OMS", "KAPITAL"] 
#Load
df = sal.load_sample("ManuEms")[keep_cols]
monetary = ["GF_VTV", "OMS", "KAPITAL"]
#Measure monetary values in million dkk in this script
for col in monetary:
    if col in df.columns:
        df[col] = df[col] / 1000

#%% Restrictions on the data
#Manufacturing
manufacturing = np.sort(df.NACE2.unique())
#Particular years
years = [2016]
df = df[df["AAR"].isin(years)]
#Only observations with non-nan CO2 emissions
df = df[df["EMS_fuels_CO2"] > 0]
assert df[CO2_var].isna().sum() == 0
assert (df[CO2_var] > 0).all()
#Only observations with non-nan Output
df = df[~df["OMS"].isna()]
#Calculate emission intensity (Emissions over output in million DKK)
df["log1_EMSINT_CO2_OMS"] = np.log(1 + df[CO2_var] / df["OMS"])
df["log_EMSINT_CO2_OMS"] = np.log(df[CO2_var] / df["OMS"])
assert (df[CO2_var] <= 0).sum() == 0
#Reset index
df = df.reset_index(drop=True)

#%% Initialize dictionary of dataframes (industries as rows, percentiles as columns)
percentiles = [0.25, 0.5, 0.75]
VARS = ["log_EMSINT_CO2_OMS"]
#initialize dictionary to hold the dataframes (first level: years, second level: variable)
perc_dict = {}
# Extra obs dictionary
extra_obs = pd.Series(2, index=manufacturing)
extra_obs.loc[[11, 17, 18, 20, 21, 23, 28]] = 3 #beverages, medie printing, paper, chemicals, pharmaceuticals, non-metallic mineral, machinery
extra_obs.loc[[33]] = 5 #machine service

#%% Calculate percentages across years and industries 
for year in years:
    perc_dict[year] = {}
    print("Calculating percentiles for year " + str(year) + ".")
    for var in VARS:
        df_perc = pd.DataFrame(index=np.sort(df["NACE2"].unique()), columns=percentiles)
        for industry in manufacturing:
            ser = df.loc[(df["NACE2"] == industry) & (df["AAR"] == year), [var, "OMS"]].sort_values(var).reset_index(drop=True)
            indexes, keep = dsfuncs.indexes_of_percentiles(ser, percentiles, extra_obs=extra_obs[industry])
            if len(indexes) > 0:
                vals = dsfuncs.values_of_percentiles(ser, indexes, extra_obs=extra_obs[industry])
                df_perc.loc[industry, keep] = vals
        perc_dict[year][var] = df_perc


#%% STATS
#Year is 2016, 22 is rubber and plastic
val = perc_dict[2016]["EMSINT_CO2_OMS"].loc[22, 0.9] / perc_dict[2016]["EMSINT_CO2_OMS"].loc[22, 0.1]
STATS = sal.add_row_to_STATS(STATS, ["90/10 ratio, Rubber and plastic, 2016, log(1+CO2/OMS), extra_obs=2", val, "37"])
#Average across industries, 1995 and 2016
EMSINT = {}
for year in [1995, 2016]:
    EMSINT[year] = pd.DataFrame(index=np.sort(df["NACE2"].unique()), columns=["val"])
    for industry in manufacturing:
        ser = df[(df["NACE2"] == industry) & (df["AAR"] == year)]["EMSINT_CO2_OMS"].sort_values().reset_index(drop=True)
        indexes, keep = dsfuncs.indexes_of_percentiles(ser, [0.1, 0.9], extra_obs=0)
        if len(indexes) > 0:
            vals = dsfuncs.values_of_percentiles(ser, indexes, extra_obs=0)
            EMSINT[year].loc[industry, "val"] = vals[1] / vals[0]

STATS = sal.add_row_to_STATS(STATS, ["EMSINT avg. across industries 2016, NACE2, 90/10, extra_obs=0", EMSINT[2016].mean()[0], "382"])
STATS = sal.add_row_to_STATS(STATS, ["EMSINT avg. across industries 1995, NACE2, 90/10, extra_obs=0", EMSINT[1995].mean()[0], "633"])
del EMSINT

#%% NAC2 names from masterdata
NACE2_names = masterdata.NACE2_names(manufacturing_only=True)

#%% Draw figures
listofTexFigures = []
translate = {
    "log1_EMSINT_CO2_OMS":"Emission intensity, " + r"$\ln(1 + \frac{\mathrm{CO}_2}{\mathrm{Output}})$",
    "unit_log1_EMSINT_CO2_OMS":r"$\ln(1 + \frac{\mathrm{tons}}{\mathrm{million DKK}})$",
    "unit_log_EMSINT_CO2_OMS":r"$\ln(\frac{\mathrm{tons}}{\mathrm{million DKK}})$",
    "EMSINT_CO2_OMS":"Emission intensity, " + r"$\frac{\mathrm{CO}_2}{\mathrm{Output}}$",
    "unit_EMSINT_CO2_OMS":r"$\frac{\mathrm{tons}}{\mathrm{million\ DKK}}$",
    "log1_EMSINT_CO2_OMS_math":r"$\ln\left(1 + \frac{\mathrm{CO}_2}{\mathrm{Output}}\right)$",
    "EMSINT_CO2_OMS_math":r"$\frac{\mathrm{CO}_2}{\mathrm{Output}}$",
    "log1_CO2":"Emissions, " + r"$\ln(1 + \mathrm{CO}_2$)",
    "unit_log1_CO2":r"$\ln(1 + \mathrm{tons})$",
    "log1_CO2_math":r"$\ln\left(1 + \mathrm{CO}_2\right)$",
    0.1:"10th",
    0.25:"25th (Lower quartile)",
    0.5:"50th (Median)",
    0.75:"75th (Upper quartile)",
    0.9:"90th"
}
#Prepare markers to use for different percentiles (usage is 'symmetric' around 0.5)
abs_diffs = pd.Series(abs(0.5 - np.array(percentiles))).unique()
markers = ['.', '*', 'o', 'D', '^'][0:len(abs_diffs)]
diffs_to_marker = dict(zip(abs_diffs, markers))
markers = {percentile : diffs_to_marker[abs(0.5 - percentile)] for percentile in percentiles}
for year in years:
    for var in VARS:
        #initialize figure and axes
        fig = figures.initialize(additional_height=1, additional_figsize=2)
        ax = figures.get_axes(fig)
        df_perc = perc_dict[year][var].replace(["Too few obs.", "Dominating obs."], np.nan).sort_values(0.5)
        #Find industries without any calculated numbers:
        all_nan_industries = list(df_perc[df_perc.isnull().all(axis=1)].index)
        #Keep only those that have at least 1 number
        df_perc = df_perc[~df_perc.isnull().all(axis=1)]
        #x-ticks (ticks are just numbers 0, 1, 2...)
        ax.set_xticks(range(0, len(df_perc)))
        #Iterate through dataframe to draw markers
        for i, industry in enumerate(df_perc.index):  
            #Values for this industry
            vals = df_perc.loc[industry, :]   
            #Draw markers
            for percentile, val in vals.iteritems():
                if val is not np.nan:
                    ax.scatter(x=i, y=val, marker=markers[percentile], color='k', s=150)
            #Calculate the vertical line
            line_range = [np.nanmin(vals), np.nanmax(vals)]
            #Only draw if it is actually a line, and not a point
            if len(pd.Series(line_range).unique()) == 2:
                ax.plot([i]*2, line_range, linewidth=1.5, color='k')
        #x-tick labels
        ax.set_xticklabels([NACE2_names[industry] for industry in df_perc.index], rotation=45, rotation_mode="anchor", ha="right", fontsize="small")
        #Construct legend from empty data series
        lines = [Line2D([0], [0], color='k', linewidth=0, marker=marker, markerfacecolor='k', markersize=16) for marker in markers.values()]
        labels = [translate[percentile] for percentile in markers.keys()]
        ax.legend(lines, labels, fontsize="large", title="Percentiles", title_fontsize="x-large", labelspacing=0.7)
        if "EMSINT" in var:
            ax.set_ylabel("Emission intensity, " + translate["unit_" + var], labelpad=4, fontsize="large", rotation=90)
        else:
            ax.set_ylabel("Emissions, " + translate["unit_" + var], labelpad=4, fontsize="large", rotation=90)
        ax.tick_params(axis="y", which="major", labelsize="medium", labelrotation=0)
        ax.set_axisbelow(True) 
        ax.yaxis.grid(color="lightgrey")

        if var[0:3] == "log":
            if var[0:4] == "log1":
                def transform_back(x, pos):
                    return round(np.exp(x) - 1, 1)
            else:
                def transform_back(x, pos):
                    return round(np.exp(x), 1)
            ax_right = ax.twinx()
            ax_right.set_ylim(ax.get_ylim())
            ax_right.yaxis.set_major_formatter(ticker.FuncFormatter(transform_back))
            ax_right.tick_params(axis="y", which="major", labelsize="medium")
            if "EMSINT" in var:
                ylabel_text = r"Tons of CO$_2$ per million DKK output"
            else:
                ylabel_text = r"Tons of CO$_2$"
            ax_right.set_ylabel(ylabel_text, fontsize="large", rotation=90, labelpad=8)  
        cap = "Heterogeneity in emission intensity, across and within industries"
        note = "Some industries have been removed due to too few observations."
        if var == "log_EMSINT_CO2_OMS":
            label = "Hetero_" + str(year)
        else:
            label = None

        listofTexFigures.append(pytex.TexFigure(fig, caption=cap, note=note, label=label))
#Print all figures to LateX
pytex.write_figs_to_latex(listofTexFigures, "Heterogeneity in emission outcomes across and within industries")

#%%