#########################
#   PYTHON FUNCTIONS
#########################


# %%
"""Functions used for calculating different elements"""
consistent = True
import pandas as pd
import numpy as np
import python_to_latex as pytex 
import masterdata
import os

# %%

def indexes_of_percentiles(df, percentiles, extra_obs, print_removed=True):
    """Takes a series and a list of percentiles, e.g. [0.25, 0.50] an returns the index relevant for that observation. 
    If too few observations are available, the function will only return the indexes of those that are allowed.
    Does not check for domination (function values_of_percentiles does that). 
    Note that to run, the primary column must be sorted (the code checks for it) and 
    the index must run as 0, 1, 2, 3, ... (the code also checks for that) 
    """

    assert isinstance(df, pd.DataFrame), "Function only takes a dataframe"
    if extra_obs > 0:
        #OMS must be in there if we must check for dominance
        if len(df.columns) == 2:
            assert df.columns[1] == "OMS", "Second column must contain turnover values (for dominance criterion)"
        elif len(df.columns) == 1:
            assert df.columns[0] == "OMS", "When only one column is supplied, it must be turnover"
        else:
            raise Exception("Number of columns must be 1 (OMS) or 2 (variable and OMS).")    
    assert df.isna().sum().sum() == 0, "Neither values nor turnover values can contain NaNs"

    var_name = df.columns[0]

    n = len(df)
    
    assert pd.Index(df[var_name]).is_monotonic, "Dataframe's column is not sorted"
    assert (df.index == range(0, n)).all(), "Dataframe index is not ordered from zero as 0, 1, 2, 3, ..."

    #Only do privacy-checks if extra_obs is positive. Setting it to zero means we show microdata directly
    if extra_obs > 0:
        #Check if there are enough observations for the outer percentiles (otherwise remove those percentiles)
        keep = [perc for perc in percentiles if min(n * perc, n*(1-perc)) > extra_obs]

        if len(keep) > 1:
            #Check if there are enough observations to have at least 5 obs. between each percentile
            #We check each gap.
            too_small_gaps = [i for i in range(0, len(keep)-1) if n * (keep[i+1] - keep[i]) < 1 + extra_obs * 2]
            if len(too_small_gaps) > 0:
                remove_indexes = []
                #Find the indexes of the percentiles to remove. Removes the percentiles farthest from 0.5 (median).
                for gap_index in too_small_gaps:
                    remove_indexes.append(gap_index + np.argmax(abs(0.5-np.array(keep[gap_index : gap_index+2]))))

                keep = [perc for i, perc in enumerate(keep) if i not in remove_indexes]
        if print_removed:
            removed = [str(perc) for perc in percentiles if perc not in keep]
            if len(removed) > 0:
                print("Number of observations were " + str(n) + " and we remove the percentiles: " + ", ".join(removed) + ".")
                
    else:
        #Calculate all if there are no identification avoidance concerns
        keep = percentiles

    indexes = [np.floor(n * perc) for perc in keep]

    return indexes, keep



def values_of_percentiles(df, indexes, extra_obs=2):
    """ Function that finds mean of specified index and surrounding observations - 
    specify extra obs. Does not accept any NaNs. df must be a dataframe of two columns 
    where the second is OMS, necessary to calculate dominance """
    
    assert isinstance(df, pd.DataFrame), "Function only takes a dataframe"
    if extra_obs > 0:
        if len(df.columns) == 2:
            assert df.columns[1] == "OMS", "Second column must contain turnover values (for dominance criterion)"
        elif len(df.columns) == 1:
            assert df.columns[0] == "OMS", "When only one column is supplied, it must be OMS"
        else:
            raise Exception("Number of columns must be 1 (OMS) or 2 (variable and OMS).")    
    assert df.isna().sum().sum() == 0, "NaNs not allowed"

    var_name = df.columns[0]
    
    assert pd.Index(df[var_name]).is_monotonic, "Dataframe's column is not sorted"
    assert (df.index == range(0, len(df))).all(), "Dataframe index is not ordered from zero as 0, 1, 2, 3, ..."

    #List for storing the calculated percentiles
    result = [np.nan] * len(indexes)

    for i, index in enumerate(indexes):
        vals = df.loc[index - extra_obs : index + extra_obs, var_name]
        #Check for domination. If extra_obs is zero, it means we are looking at microdata and so ignore disclosure avoidance concerns
        if extra_obs > 0:
            if calc_top2_share(df.loc[index - extra_obs : index + extra_obs, "OMS"]) > 0.85:
                result[i] = "Dominating obs."
                # Update to increase number of observations until dominance criteria is fulfilled?
            else:
                result[i] = vals.mean()
        else:
            result[i] = vals.mean()

    return result

def calc_top2_share(ser):
    assert ser.sum() > 0
    return ser.sort_values().tail(2).sum()/ser.sum()
    

def indexes_of_percentiles_grouped(df, percentiles, extra_obs, print_removed=True):

    assert isinstance(df, pd.DataFrame), "Function only takes a dataframe"
    assert len(df.columns) == 2, "Exactly two columns expected"
    assert df.columns[1] == "OMS", "Second column must contain turnover values (for dominance criterion)"
    assert df.isna().sum().sum() == 0, "Neither values nor turnover values can contain NaNs"

    var_name = df.columns[0]

    n = len(df)    

    df = df.reset_index(drop=True)
    assert pd.Index(df[var_name]).is_monotonic, "Dataframe's column is not sorted"
    assert (df.index == range(0, n)).all(), "Dataframe index is not ordered from zero as 0, 1, 2, 3, ..."

    #Only do privacy-checks if extra_obs is positive. Setting it to zero means we show microdata directly
    if extra_obs > 0:
        #Check if there are enough observations for the outer percentiles (otherwise remove those percentiles)
        keep = [perc for perc in percentiles if min(n * perc, n*(1-perc)) > extra_obs]

        if len(keep) > 1:
            #Check if there are enough observations to have at least 5 obs. between each percentile
            #We check each gap.
            too_small_gaps = [i for i in range(0, len(keep)-1) if n * (keep[i+1] - keep[i]) < 1 + extra_obs * 2]
            if len(too_small_gaps) > 0:
                remove_indexes = []
                #Find the indexes of the percentiles to remove. Removes the percentiles farthest from 0.5 (median).
                for gap_index in too_small_gaps:
                    remove_indexes.append(gap_index + np.argmax(abs(0.5-np.array(keep[gap_index : gap_index+2]))))

                keep = [perc for i, perc in enumerate(keep) if i not in remove_indexes]
        if print_removed:
            removed = [str(perc) for perc in percentiles if perc not in keep]
            if len(removed) > 0:
                print("Number of observations were " + str(n) + " and we remove the percentiles: " + ", ".join(removed) + ".")
                
    else:
        #Calculate all if there are no identification avoidance concerns
        keep = percentiles

    indexes = [np.floor(n * perc) for perc in keep]

    #List for storing the calculated percentiles
    result = pd.Series(data=np.nan, index=keep)

    for i, index in enumerate(indexes):
        vals = df.loc[index - extra_obs : index + extra_obs, var_name]
        #Check for domination. If extra_obs is zero, it means we are looking at microdata and so ignore disclosure avoidance concerns
        if extra_obs > 0:
            topshare = calc_top2_share(df.loc[index - extra_obs : index + extra_obs, "OMS"])
            if topshare > 0.85:
                result.loc[keep[i]] = "Dominating obs."
                print(df.loc[index - extra_obs : index + extra_obs, :])
                raise Exception("Dominating obs. with share: " + str(calc_top2_share(df.loc[index - extra_obs : index + extra_obs, "OMS"])))
                
        result.loc[keep[i]] = vals.mean()
        
    return result


def newvar_prio(row, prio_list, zero_equals_nan=True):
    """ Function which combines multiple variables columns in row to produce a new variable's value. Prioritizes according to the order of prio_list"""
    val = np.nan
    stop = len(prio_list)
    count = 0
    for ele in prio_list:
        if zero_equals_nan:
            if row[ele] <= 0:
                row.loc[ele] = np.nan
        else:
            if row[ele] < 0:
                row.loc[ele] = np.nan
    while np.isnan(val):
        if ~np.isnan(row[prio_list[count]]):
            val = row[prio_list[count]]
        count += 1
        if count == stop:
            break 
    return val

def newvar_mean(row, sources_list):
    """Creates a new value by averaging different sources/columns in row.
    # If a row is only in one source, the mean is simply that observation"""
    for ele in sources_list:
        if row[ele] <= 0:
            row.loc[ele] = np.nan
    
    if row.loc[sources_list].isna().sum() < len(row.loc[sources_list]):
        mean = np.nanmean(row.loc[sources_list])
    else:
        mean = np.nan
    return mean

#%% Sum stats funcs

# %% calculate specified percentile(s) for a row of values, and specified extra obs
def pctiles(df, percentiles, extra_obs=10):
    df = df.sort_values(df.columns[0]).reset_index(drop=True)
    indexes, _ = indexes_of_percentiles(df, percentiles=percentiles, extra_obs=extra_obs)
    pct = values_of_percentiles(df, indexes, extra_obs=extra_obs)
    return pct

# %% calculate selected percentiles:
def percentile_calc(x, var):
    if var == "OMS":
        vars = ['OMS']
    else:
        vars = [var, "OMS"]
    x["10 pct"] = pctiles(x[vars], percentiles=[0.10])[0]
    x["25 pct"] = pctiles(x[vars], percentiles=[0.25])[0]
    x["Median"] = pctiles(x[vars], percentiles=[0.5])[0]
    x["75 pct"] = pctiles(x[vars], percentiles=[0.75])[0]
    x["90 pct"] = pctiles(x[vars], percentiles=[0.90])[0]  
    x = x.drop_duplicates(subset=["10 pct","25 pct", "Median", "75 pct", "90 pct"]) # 
    return x[["10 pct","25 pct", "Median", "75 pct", "90 pct"]] #  

    
#%%
def sum_tabs(df, varlist, time_var="AAR", describe_stats=["count", "mean", "std"], quantiles_on=True, positive=True, min_count=5): #, extra_obs=5
    """Function that calculates specified summary stats, for all years possible. Each variable in its own table """
    # Build to take more flexible summary statisitics. 
    table_dict = {}
    
    # Calculate table for each variable
    for var in varlist:
        assert var in df.columns, var + " is not a column in the dataframe"
        df_var = df[df[var].notnull()].copy()
        if positive:
            df_var = df_var[df_var[var] > 0].copy()
        table = pd.DataFrame(columns=[time_var])
        table[time_var] = df[time_var].unique()

        # Add simple stats:
        stats = df_var[[time_var, var]].groupby(time_var).describe(percentiles=[],include=[np.number]).sum(level=1,axis=1)[describe_stats] #, "25%", "50%", "75%"]]
        stats["total"] = stats["count"]*stats["mean"]
        table = table.merge(stats, how="left", on=time_var)
    
        df_var = df_var[df_var[time_var].isin(table[table["count"]>min_count][time_var])]

        # Add quantiles:
        if quantiles_on:
            if var == "OMS":
                vars = ['OMS']
            else:
                vars = [var, "OMS"]
            quantiles = df_var[[time_var]+ vars].groupby(time_var).apply(percentile_calc, var=var)
            table = table.merge(quantiles, how="left", on=time_var)

        table = table[table["count"] > min_count]
        table = table.sort_values(time_var)

        # Translate summary stats names:    
        table = table.rename(columns={k:masterdata.translate_stat(k) for k in table.columns})#.replace("_","")
        table_dict[var] = table
    return table_dict

def specific_variable_restriction(var):
    restrictions = {
        "OMS":"positive",
        "CIP":"nonnan"
    }
    if var in restrictions.keys():
        return restrictions[var]
    else:
        return "positive"


def sumstats_var_time(df, vars_to_report, time_var="AAR", agg_stat="count", translate_vars=True):
    """Function that calculates the specified summary stat, for selected variables, for all possible time periods (years) """
    table = pd.DataFrame(columns=[time_var])
    table[time_var] = df[time_var].unique()
    for var in vars_to_report:
        assert var in df.columns, var + " is not a column in the dataframe"
        if specific_variable_restriction(var) == "positive":
            new_col = df[[time_var, var]][(df[var].notna()) & (df[var] > 0)].copy()
        elif specific_variable_restriction(var) == "nonnan":
            new_col = df[[time_var, var]][(df[var].notna())].copy()
        new_col = new_col.groupby(time_var).agg([agg_stat]).sum(level=0, axis=1)
        if translate_vars:
            new_col.rename(columns={var:masterdata.translate_var(var)}, inplace=True)
        table = table.merge(new_col, how="left", on=time_var)
    table = round_large_numbers(table, axis=1)
    if translate_vars:
        table.rename(columns={time_var:masterdata.translate_var(time_var)}, inplace=True)
    return table

def group_var_time(df, group, var, time_var="AAR", mean=True, total=False, total_row=False):
    table = pd.DataFrame(columns=[group])
    table[group] = df[group].unique()
    for year in list(df[time_var].unique()):
        new_col = df[[group, var, time_var]][(df[var].notna()) & (df[var] !=0 ) & (df[time_var] == year )].copy()
        new_col = new_col.rename(columns={var:year}).round(2)
        table = table.merge(new_col[[group, year]], how="left", on=group)
    if mean == True:
        table["Mean"] = table.iloc[:,1:].mean(axis=1).round(2)
    if total == True:
        table["Mean"] = table.iloc[:,1:].sum(axis=1).round(2)
    if total_row == True:
        new_row = table.sum(axis=0).round(2)
        table = table.append(new_row, ignore_index=True)
    return table

# %% Format tables and print nicely
def create_and_print_sumstats(df, varlist, data_name="", quantiles_on=True, positive=True, time_var="AAR", min_count=5):
    tables = sum_tabs(df, varlist=varlist, quantiles_on=quantiles_on, positive=positive, time_var=time_var, min_count=min_count)
    listoftextbls = []
    for var in varlist:
        caption = "Summary stats for " + masterdata.translate_var(var)#var.replace("_","")
        note = "Count indicates the amount of firm observations. "
        note += "To comply with DST discretion rules we calculate percentiles using 4 extra observations. We indicate when 2 observations are 'dominating'."
        label = "sum_stats_"+var+data_name
        listoftextbls.append(pytex.TexTable(tables[var].rename(columns={"AAR":"Year"}), caption=caption, note=note, label=label))

    pytex.write_tbls_to_latex(listoftextbls, filename="Summary_stats_central_vars_" + data_name)


#%% 
def tab_var_stats(df, varlist, sum_stats):
    """Develop a function that creates a table with var as rows and summary stats as columns. Thus no time dimension."""
    table = pd.DataFrame(columns=["variable"] + sum_stats)
    for var in varlist:
        df_var = df[df[var].notna()].copy()
        var_sumstats = [masterdata.translate_var(var)]
        for ss in sum_stats:
            if ss == "N":
                new_val = df_var[var].count() 
            elif ss == "mean":
                new_val = df_var[var].mean()
            elif ss == "std":
                new_val = df_var[var].std()
            elif ss == "sum":
                new_val = df_var[var].sum()
            elif ss == "median":
                new_val = pctiles(df_var[[var, "OMS"]], [0.5])
            elif ss == "10 pct":
                new_val = pctiles(df_var[[var, "OMS"]], [0.1])    
            elif ss == "25 pct":
                new_val = pctiles(df_var[[var, "OMS"]], [0.25])
            elif ss == "75 pct":
                new_val = pctiles(df_var[[var, "OMS"]], [0.75])
            elif ss == "90 pct":
                new_val = pctiles(df_var[[var, "OMS"]], [0.9])
            elif ss == "activity_share":
                assert var + "_activity_share" in df.columns, "Variable " + var + " must exist as '" + var + "_activity_share' in dataframe" 
                new_val = df_var[var + "_activity_share"].sum() * 100
            else:
                print("summary statistic (" + str(ss) + ") requested which is not implemented currently")
            var_sumstats = var_sumstats + [new_val]
        new_row = pd.DataFrame([var_sumstats], columns=["variable"] + sum_stats)
        table = table.append(new_row)
    table.index = table.variable
    table = table[sum_stats].copy()
    table = round_large_numbers(table, axis=1)
    table.rename(columns={s:masterdata.translate_stat(s) for s in sum_stats}, inplace=True)
    return table

def round_large_numbers(df, axis=1):
    assert isinstance(df, pd.DataFrame)
    if axis == 1:
        for col in df.columns:
            numeric_rows = df[col][(df[col].apply(lambda x: isinstance(x, float))) | (df[col].apply(lambda x: isinstance(x, int)))].index
            if len(numeric_rows) > 0:
                if ((df.loc[numeric_rows, col] > 1000).all()) & (df.loc[numeric_rows, col].mean() > 100_000):
                    float_rows = df[col][(df[col].apply(lambda x: isinstance(x, float)))].index
                    df.loc[float_rows, col] = df.loc[float_rows, col].round(0)
    elif axis == 0:
        raise Exception("axis = 0 not implemented yet.")
    return df

# %%
def full_table(df_dict, varlist, sum_stats=["N", "mean", "std"]):
    """ Returns combined table """
    tables = {}
    for df_key in df_dict:
        tables[df_key.replace("_"," ")] = tab_var_stats(df=df_dict[df_key], varlist=varlist, sum_stats=sum_stats)
    summary_table = pd.concat(tables, axis=1, keys=list(tables.keys()), join="inner").reset_index()
    summary_table.rename(columns={"variable":""}, inplace=True)
    return summary_table

# %% Consistency funcs:
crosswalk = "crosswalk_gfansatte_step1_1_1995_2017.dta"
cvr_key = pd.read_stata("i://Workdata//706651//users//August//Projects//TradeAndEmissions/data_construction//CVRNR_consistency//"+crosswalk)
cvr_key = cvr_key.rename(columns={"jurnr":"CVRNR"})
cvr_key["CVRNR"] = cvr_key.CVRNR.astype(float)
# %%
translate_CVRNR = cvr_key.sort_values(["end_year"]).copy()
if consistent:
    translate_CVRNR["CVRNR_new"] = translate_CVRNR.groupby(["id"])["CVRNR"].transform("last")
else:    
    translate_CVRNR["CVRNR_new"] = translate_CVRNR["CVRNR"]

# %%
def update_CVRNR(df, translate_CVRNR=translate_CVRNR[["CVRNR", "CVRNR_new", "start_year"]], primary_firm=False, drop_start_year=True):
    df = df.merge(translate_CVRNR, how="left", on="CVRNR")
    if primary_firm:
        df["primary"] = 1
        df.loc[(df["CVRNR"] != df["CVRNR_new"]) & (~df["CVRNR_new"].isna()), "primary"] = 0
    df.loc[~df["CVRNR_new"].isna(), "CVRNR"] = df["CVRNR_new"]
    df = df.drop(columns="CVRNR_new")
    if drop_start_year == True:
        df = df.drop(columns="start_year")
    else:
        df = df.rename(columns={"start_year":"change_year"})
    return df




def id_consistency(df, select_vars, sum_vars=None, mean_vars=None, cvr_key=translate_CVRNR[["CVRNR", "CVRNR_new", "start_year"]]):
    """Applies the cvr_consistency key. Sums sumable variables, and selects variables where relevant (industry) """
    df = update_CVRNR(df, translate_CVRNR=cvr_key, primary_firm=True)
    if sum_vars == None:
        sum_vars = [var for var in df.columns if var not in select_vars+["CVRNR", "AAR"]]

    # In years where same ID has more CVRNRs choose variables based on firm that survives longest.
    # This is for categorical variables such as NACE, where mean or sum does not make sense!
    df = df.sort_values(["CVRNR", "primary"])
    df = df.drop(columns="primary")
    selected = df.groupby(["CVRNR","AAR"])[select_vars].last().reset_index() 
    # For variables that can be summed: sum
    summed = df.groupby(["CVRNR","AAR"])[sum_vars].sum().reset_index()
    if mean_vars != None:
    # For variables that can be "meaned":
        meaned = df.groupby(["CVRNR", "AAR"])[mean_vars].mean().reset_index()
    #Combine
    df = selected.merge(summed, how="left", on=["CVRNR","AAR"])
    if mean_vars != None:
        df = df.merge(meaned, how="left", on=["CVRNR","AAR"])
    
    return df


# %% Function that returns predicted valued:
def load_fe_panel(name="panel_FE.dta", path=None):
    if path is None:
        path = os.getcwd().split("TradeAndEmissions")[0] + "TradeAndEmissions/Offshoring/Regression/code"
    df = pd.read_stata(path + "/" + name)
    return df

def reg_predict(df=None, var_coef_dct=None, fe_cols=None, name="name"):
    if df is None:
        df = load_fe_panel()
    df["predicted_"+name] = 0
    if fe_cols is not None:
        df["predicted_"+name] = df["predicted_"+name] + df[fe_cols].sum(axis=1)
    if var_coef_dct is not None:
        for var in var_coef_dct.keys():
            df["predicted_"+name] = df["predicted_"+name] + df[var] * var_coef_dct[var]
    return df


def predictions(prediction_dct=None):
    """calculates the standard predictions"""
    if prediction_dct is None:
        prediction_dct = {
            "log_EMS_ENERGI_CO2_int":[{"log_offshoring_allyears":-0.517}, None], 
            "log_sales": [{"CN_DK_FG_NACE4_share":-6}, None]
            }
    df = load_fe_panel()
    for predict_var in list(prediction_dct.keys()):
        df = reg_predict(df=df, 
                         var_coef_dct=prediction_dct[predict_var][0], 
                         fe_cols=prediction_dct[predict_var][1], 
                         name=predict_var)
    return df


#%%
