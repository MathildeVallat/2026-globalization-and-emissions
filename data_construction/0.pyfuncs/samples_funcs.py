#########################
#   PYTHON FUNCTIONS
#########################


# %% 
""" Constructs estimation samples for use in other codes. """
# %%
# Insert folder name here
this_folder = "Sample_selection"
consistent = True
##########
import os
user = {"FIWY6651":"Jonathan", "FFYF6651":"August"}.get(os.getlogin().upper())
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/Offshoring/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())
sys.path.append("../../pyfuncs")
import add_instruments


def year_ems(df, var="employment"):
    return(df.copy().groupby("AAR")[var].agg(["sum", "count"]).round())

def year_stats(df, vars_extra=None, name="Test"):
    activity_vars = ["OMS", "offshoring_allyears", "MVRD", "EMS_ENERGI_CO2"]
    if vars_extra is not None:
        activity_vars += vars_extra
    dsfuncs.create_and_print_sumstats(df, activity_vars, data_name=name, time_var="AAR", positive=False)

def initial_var(df, var):
    """ In the given panel, for each firm, finds the relevant industry code for that firm's first year of existence in the panel"""
    first_val = df.loc[df.groupby("CVRNR")["AAR"].idxmin(), ["CVRNR", var]].rename({var:"init_" + var}, axis="columns")
    df = df.merge(first_val, how="inner", on="CVRNR")
    return df


#%%
def clever_split_func(number, AAR, medians):
    median = list(medians[AAR].values)
    val = 0
    i=0
    while i < len(median):
        cutoff = median[i]
        if number < cutoff:
            val = i
            break # end
        else:
            if i == len(median)-1:
                val = i+1
                break
            else:
                i+=1    
    return val

# %%
def clever_split(df, var, groups=2, name="top_"):
    df = df.sort_values("AAR")
    periods = df.AAR.unique()
    # find median of each period
    medians = {}
    pcts = list(range(0, groups))
    pcts = [num/groups for num in pcts][1:]
    for period in periods:
        medians[period] = df[df.AAR == period][var].quantile(pcts)
    # for each cvrnr, find first year
    tops = df.groupby("CVRNR").first().apply(lambda x: clever_split_func(x[var], x["AAR"], medians), axis=1)
    df = df.merge(tops.to_frame(), how="left", on="CVRNR")
    df = df.rename(columns={0:name+var}) 
    # mark as top or bot for all occurrences.
    return df
# %%

def remove_singletons(df, req=2):
    return df.groupby("CVRNR").filter(lambda x: len(x) >= req).reset_index(drop=True)

def remove_outliers(df, var, upper=0.99, lower=0):
    outliers_upper = df.groupby("CVRNR")[var].mean() > df.groupby("CVRNR")[var].mean().quantile(upper)
    outliers_lower = df.groupby("CVRNR")[var].mean() < df.groupby("CVRNR")[var].mean().quantile(lower)
    outliers_lower = outliers_lower.to_frame(name="outliers_lower").reset_index()
    outliers_upper = outliers_upper.to_frame(name="outliers_upper").reset_index()
    df = df.merge(outliers_lower, on=["CVRNR"])
    df = df.merge(outliers_upper, on=["CVRNR"])
    print("Mean "+ str(var) +": With outliers: " + str(df[var].mean()))
    df = df[(df.outliers_upper == False) & (df.outliers_lower == False)]
    print("Mean "+ str(var) +": Without outliers: " + str(df[var].mean()))
    return df

def load_ES_flows(name):
    hs6_nace4 = sal.load_basic_dataset("ChineseImportCompetition/hs6_NACE4_bridge.pkl")
    df = sal.load_basic_dataset("WorldExportSupply/world_market_"+name+".pkl")
    df = df.merge(hs6_nace4[["NACE4", "hs6"]], how="left", on="hs6")
    df = df[["AAR", "NACE4", name + "_market_hs6"]].groupby(["AAR", "NACE4"]).sum().reset_index()
    df = df.rename(columns={name + "_market_hs6":name+"_market_NACE4"}) 
    return df

# %% 
def help_share_calc(dff, init_year_denom, col_name, drop_IP_markets=True):
    if init_year_denom:
        dff = dff.sort_values(["AAR", "NACE4"])
        dff["bot_var"] = dff.groupby("NACE4")["bot_var"].transform("first")
    dff.loc[dff["bot_var"] <=0, "bot_var"] = np.nan
    dff.loc[dff["bot_var"] <=0, "top_var"] = np.nan
    dff.loc[dff["bot_var"].isna(), "top_var"] = np.nan
    assert (dff["bot_var"] == 0).any() == False, "some bot vars are zero"
    dff[col_name] = dff["top_var"].divide(dff["bot_var"])
    assert dff[col_name].isin([np.inf, -np.inf]).any() == False, "some values are inf or minus inf"
    if drop_IP_markets:
        dff = dff.drop(columns=["top_var", "bot_var"])
    return dff

def calc_ES_instrument(origin, destination, init_year_denom=False, name=None):
    df = load_ES_flows(origin+"_"+destination) # Should be "CN_"+destination_name
    df = df.rename(columns={df.drop(columns=["AAR", "NACE4"]).columns[0]:"top_var"})
    df["NACE4"] = df["NACE4"].astype(int)
    df2 = load_ES_flows("ROW_"+destination) # Should be "ROW_"+destination_name # Check at DK er ekskluderet. 
    df2 = df2.rename(columns={df2.drop(columns=["AAR", "NACE4"]).columns[0]:"bot_var"})
    df2["NACE4"] = df2["NACE4"].astype(int)
    df = df.merge(df2, how="left", on=["AAR", "NACE4"])
    df = help_share_calc(df, init_year_denom=init_year_denom, col_name="ES")
    if name != None:
        df = df.rename(columns={"ES":name})
    return df

def calc_IP_share(top_var, bot_var_plus, bot_var_minus=None, init_year_denom=False, name=None, drop_IP_markets=True):
    IP = sal.load_basic_dataset("ImportPenetrationAndInstrumentsCollection/ImportPenetration_outer.pkl")
    IP["top_var"] = IP[top_var].fillna(0)
    if bot_var_minus == None:   
        IP["bot_var"] = IP[bot_var_plus].sum(axis=1)
        assert IP["bot_var"].isna().any() == False, "some botvars are nan"
    elif bot_var_minus != None:
        IP["bot_var"] = IP[bot_var_plus].sum(axis=1).sub(IP[bot_var_minus].sum(axis=1)) 
    dff = help_share_calc(IP[["AAR", "NACE4", "top_var", "bot_var"]].copy(), init_year_denom=init_year_denom, col_name="IPvar", drop_IP_markets=drop_IP_markets)
    if name != None:
        dff = dff.rename(columns={"IPvar":name})
    if drop_IP_markets == False:
        dff = dff.rename(columns={"top_var":name+"_top", "bot_var":name+"_bot"})
    return dff


