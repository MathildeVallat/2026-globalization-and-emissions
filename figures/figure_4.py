################
#  FIGURE 4
################



# %% Packages
""" Calculates the hs6 emission intensities from the Exiobase bridge and the Exiobase emission intensity data """
this_folder = "Exiobase"
##########
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())

#%% Load data
dff = sal.load_basic_dataset("ChineseImportCompetition/Imports_NACE4_country_hs6_outside_manufacturing.pkl")[["AAR", "hs6", "NACE4", "land", "vrd"]]
dff = dff.loc[dff.land.isin([720, 740])].groupby(["AAR", "hs6", "NACE4"])["vrd"].sum().reset_index()
dff["NACE4"] = dff["NACE4"].astype(float)
sample = sal.load_sample("main")[["AAR", "NACE4"]].drop_duplicates()
df2 = sample.merge(dff, on=["AAR", "NACE4"], how="left")
df2["vrd"] = df2["vrd"].fillna(0) 
emsint = sal.load_basic_dataset("Exiobase/exio_region_hs6_emsint_allyears")
for c in ["CN", "DK"]:
    df2 = df2.merge(emsint.loc[(emsint.exio_region == c), ["AAR", "hs6", "M_total", "S_total"]].rename(columns={"S_total":"S_total_" + c, "M_total":"M_total_" + c}), on=["AAR", "hs6"], how="left")
    for t in ["S", "M"]:
        df2[t+"_total_" + c] = df2[t+"_total_" + c].astype(float)
#Remove the hs6 flows that do not exist in Exiobase
df2 = df2[~df2[["M_total_CN", "S_total_CN", "M_total_DK", "S_total_DK"]].isnull().all(axis=1)].reset_index(drop=True)
#Remove the year dimension by averaging across years
df = df2.groupby(["hs6"])[["vrd", "M_total_CN", "M_total_DK"]].mean().reset_index().sort_values("vrd")
#Remove observations above the 99th percentile for each country (also removes the other country's value for that product)
df = df.loc[((df["M_total_CN"] <= dsfuncs.pctiles(df[["M_total_CN"]], [0.99], extra_obs=0)[0]) & (df["M_total_DK"] <= dsfuncs.pctiles(df[["M_total_DK"]], [0.99], extra_obs=0)[0])), :]

#%% Unweighted histogram
fig =  figures.initialize()
ax = figures.get_axes(fig)
bins = np.linspace(0, 1, 50)
ax.hist(df["M_total_CN"], bins=bins, alpha=0.5, label="China", density=True, edgecolor="k", color="black")
ax.hist(df["M_total_DK"], bins=bins, alpha=0.5, label="Denmark", density=True, edgecolor="k", color="lightgrey")
ax.set_xlabel("Emission intensity")
ax.legend()
figs = []
note = "The figure compares emission intensities between China and Denmark at the Exiobase product level." + \
       " The emission intensity of a given Exiobase product is the across-year average." + \
       " The included HS6 products are those that enter at least one firm's import penetration measure." + \
       " Some HS6 products are not represented in Exiobase and are excluded. The histogram is normalized so" + \
       " it integrates to one."
figs.append(pytex.TexFigure(fig, caption="Histogram of emission intensities of Denmark and China", note=note, label="emsint_exiobase_histogram_unweighted"))
pytex.write_figs_to_latex(figs, filename="Histograms of Exiobase product emission intensities")

#%% 