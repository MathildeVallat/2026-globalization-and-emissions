################
#  TABLE A3
################

# %% This programme uses a panel dataset created in previous folder. 
this_folder = "Descriptive/Standard_summary_stats"
##########
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/Offshoring/" + this_folder + "/code")
exec(open("../../../../pyfuncs/packages.py").read())
sys.path.append("../../../pyfuncs")

#%% Summary stats related to offshoring, imports and products more specifically
listoftextbls = []
imports_product_country = sal.load_basic_dataset("Offshoring/imports_product_country.pkl")
write_DST_note = False
presample_product_country = sal.load_basic_dataset("WorldExportSupply/presample_product_country_consistent.pkl")
#Load panel
panel_file = "main"
offshoring_var = "offshoring_allyears"
PANEL = sal.load_sample(panel_file)[["CVRNR", "AAR", offshoring_var, "OMS"]]
#Merge product-flows onto panel
df = PANEL.merge(imports_product_country, how="left", on=["CVRNR", "AAR"], indicator=True)
assert (df["_merge"] == "left_only").sum() == 0, "Some CVR-Year combinations were not found in products"
df.drop(columns=["_merge"], inplace=True)

# %% Create D_offshoring_allyears from all_products
all_products = sal.load_basic_dataset("Offshoring/all_products.pkl")
df["hs4"] = df["hs6"].apply(lambda x: x[0:4])
df = df.merge(
    all_products[["CVRNR", "hs4"]].drop_duplicates(),
    how="left", on=["CVRNR", "hs4"], indicator="D_offshoring_allyears"
)
df["D_offshoring_allyears"] = df["D_offshoring_allyears"] == "both"

#%% Calculations
df_presample = presample_product_country[presample_product_country["2years"].astype(bool)]
df["D_import"] = pd.to_numeric(df["import"] * df["D_" + offshoring_var])
assert not (df[offshoring_var].round(5) != df.groupby(["AAR", "CVRNR"])["D_import"].transform(sum).round(5)).any(),\
    "Offshoring flows do not match"

#%% Merge
df = df.merge((df.groupby("CVRNR")["AAR"].min() - 1).reset_index().merge(df_presample, 
                                                                            on=["CVRNR", "AAR"], 
                                                                            how="left")[["CVRNR", "hs6", "country"]], 
                on=["CVRNR", "hs6", "country"], 
                how="left", 
                indicator="pre_sample")
#Replace values in pre_sample column. 'both' means True.
df["pre_sample"] = df["pre_sample"].replace({"left_only":False, "both":True})
#The two columns are unnamed, but are Statistic and its value
columns = [" ", "All import flows", "Offshoring flows only"]
gap = [" "] * len(columns)
rows = []
panel_num = 0
#Total products
rows.append(["Panel A: Totals", " ", " "])
panel_num += 1
rows.append(["Total unique products (HS6-codes)"] + 
            [len(df2["hs6"].unique()) for df2 in [df, df[df["D_" + offshoring_var]]]])
#Yearly origin-products (average across years)
rows.append(["Avg. yearly unique origin-products"] + 
            [int(round(df2[["AAR", "hs6", "country"]].drop_duplicates().groupby("AAR")["hs6"].count().mean(), 0)) 
            for df2 in [df, df[df["D_" + offshoring_var]]]])
#Total product-country
rows.append(["Total unique origin-products"] + 
            [len(df2[["hs6", "country"]].drop_duplicates()) for df2 in [df, df[df["D_" + offshoring_var]]]])
rows.append(gap)
rows.append(["Panel B: Origin-product-level", " ", " "])
# Check that at least 5 firms are used and that no two firms account for more than 85 percent of turnover """
assert len(df["CVRNR"].unique()) >= 5
assert df.groupby("CVRNR")["OMS"].mean().sort_values().tail(2).sum()/df.groupby("CVRNR")["OMS"].mean().sum() <= 0.85
#Number of firms importing a given product (median product) #Can calculate median directly since this is not a firm-variable, but rather a constructed product-level variable
rows.append(["Number of firms importing an origin-product, median product"] + \
        [round(df2[["AAR", "hs6", "country", "CVRNR"]].groupby(["AAR", "hs6", "country"])["CVRNR"].count().reset_index().groupby("AAR")["CVRNR"].median().mean(), 2) 
        for df2 in [df, df[df["D_" + offshoring_var]]]])
#Number of firms importing a given product (average product)
rows.append(["Number of firms importing an origin-product, average product"] +
            [round(df2[["AAR", "hs6", "country", "CVRNR"]].groupby(["AAR", "hs6", "country"])["CVRNR"].count().reset_index().groupby("AAR")["CVRNR"].mean().mean(), 2) \
                    for df2 in [df, df[df["D_" + offshoring_var]]]])
rows.append(gap)
rows.append(["Panel C: Firm-level number of products", " ", " "])
#Product-countries per firm (median firm)
rows.append(["Number of origin-products, median firm"] + \
            [round(df2[["AAR", "CVRNR", "hs6", "country", "OMS"]]
                   .drop_duplicates(subset=["AAR", "CVRNR", "hs6", "country"])
                   .groupby(["AAR", "CVRNR"])
                   .agg({"hs6":"size", "OMS":"max"})
                   .sort_values("hs6")
                   .reset_index()
                   .groupby("AAR")["hs6", "OMS"]
                   .apply(lambda x: dsfuncs.indexes_of_percentiles_grouped(x, [0.5], extra_obs=4))[0.5]
                   .mean(), 2) for df2 in [df, df[df["D_" + offshoring_var]]]])
#Product-countries per firm (average firm)
rows.append(["Number of origin-products, average firm"] + [round(df2[["AAR", "CVRNR", "hs6", "country"]].drop_duplicates().groupby(["AAR", \
    "CVRNR"]).count()["hs6"].reset_index().groupby("AAR")["hs6"].mean().mean(), 2) for df2 in [df, df[df["D_" + offshoring_var]]]])
rows.append(gap)
rows.append(["Panel D: Share of total value of flows", " ", " "])
#Top 2, median
rows.append(["2 most imported origin-products, median firm"] + \
[round(df2.groupby(["AAR", "CVRNR"])["import", "OMS"]
          .agg({"import": lambda grp: grp.nlargest(2).sum() / grp.sum(), "OMS":"max"})
          .reset_index()
          .sort_values("import")
          .groupby("AAR")["import", "OMS"]
          .apply(lambda x: dsfuncs.indexes_of_percentiles_grouped(x, [0.5], extra_obs=30))
          .mean(), 2)[0.5] for df2 in [df, df[df["D_" + offshoring_var]]]])
#Top 5, median
rows.append(["5 most imported origin-products, median firm"] + \
[round(df2.groupby(["AAR", "CVRNR"])["import", "OMS"]
          .agg({"import": lambda grp: grp.nlargest(5).sum() / grp.sum(), "OMS":"max"})
          .reset_index()
          .sort_values("import")
          .groupby("AAR")["import", "OMS"]
          .apply(lambda x: dsfuncs.indexes_of_percentiles_grouped(x, [0.5], extra_obs=30))
          .mean(), 2)[0.5] for df2 in [df, df[df["D_" + offshoring_var]]]])
#pre-sample flows
rows.append(["Pre-sample origin-products, aggregate"] + [round(df2[df2["pre_sample"]]["import"].sum() / df2["import"].sum(), 2) for df2 in [df, df[df["D_" + offshoring_var]]]])
rows.append(gap)
rows.append(["Panel E: Share of imports", " ", " "])
#Offshoring of imports
rows.append(["Offshoring, aggregate", round(df.groupby("AAR").apply(lambda grp: sum(grp["D_import"]) / \
                                                    sum(grp["import"])).mean(), 2), "-"])
#Offshoring of imports, median firm
rows.append(["Offshoring, median firm", \
             round(df.groupby(["AAR", "CVRNR"])["D_import", "import", "OMS"]
                     .apply(lambda grp: pd.Series({"share":grp["D_import"].sum() / grp["import"].sum(), "OMS":grp["OMS"].max()}))
                     .sort_values("share")
                     .reset_index()
                     .groupby("AAR")["share", "OMS"]
                     .apply(lambda x: dsfuncs.indexes_of_percentiles_grouped(x, [0.5], extra_obs=20))
                     .mean()[0.5], 2),
             "-"])
#percentile (for text)
df.groupby(["AAR", "CVRNR"])["D_import", "import"].apply(lambda grp: sum(grp["D_import"]) / sum(grp["import"])).reset_index().groupby("AAR")[0].quantile(0.25).mean()

#%% Output the table
assert (df.groupby(["AAR", "CVRNR"])["D_import"].sum() == 0).sum() == 0, "Offshoring is zero in at least one firm-year" 
note = "This table presents calculations from firm-year-origin-product import flows. " + \
        "An origin-product is a combination of an origin country and an HS6 product code. " + \
        "All panels except Panel A (rows 1 and 3) calculate the stated statistic for each year separately and then reports the across-year average. " + \
        "The columns indicate the set of import flows (all or only those categorized as offshoring) used to calculate the statistic. " + \
        "\\item Panel B calculates the number of unique origin-products that a firm has in a given year, " + \
        "and then reports the median and average firm respectively. " + \
        "\\item Panel C calculates for each origin-product, how many firms that import it, and presents the median and average products. "
note += "\\item Panel D, the first two rows, take each firm-year and calculates the share that the 2/5 most imported origin-products " + \
    "have out of that firm-year's total imports and offshoring respectively, " + \
    "and reports those statistics for the median firm. " + \
    "The third row of panel D reports the fraction of total values that the flows of pre-sample origin-products account for. " + \
    "The pre-sample origin-products are firm-specific and correspond to the origin-products that a firm has imported in the two years " + \
    "prior to the first year that the firm enters the regression sample. These pre-sample origin-products correspond to those used for the shares " + \
    "in our Bartik shift-share instrument for our IV-regressions. "
note += "\\item Panel E calculates the fraction of total imports (either at the aggregate or inside each firm-year) that offshoring flows constitute. "
if write_DST_note:
    note += "\\item All calculations comply with the rules of Statistics Denmark (including dominance criterion)."

if panel_file == "main":
    caption = "Summary statistics regarding importing behavior"
    label = "sumstats_offshoring"
else:
    caption = "Summary statistics regarding offshoring behavior, sample: " + panel_file.replace("_", " ")
    label = None

listoftextbls.append(pytex.TexTable(pd.DataFrame(rows, columns=columns), caption=caption, note=note, label=label))

pytex.write_tbls_to_latex(listoftextbls, filename="Summary stats for offshoring")

#%%