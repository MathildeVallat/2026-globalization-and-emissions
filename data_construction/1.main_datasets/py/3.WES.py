##############################################
#               WES
##############################################





# %% Packages
# %%
"""
The program computes firm-level instruments for offshoring and exports, respectively. 
These are the World Export Supply (WES) and World Import Demand (WID). 
"""
# Insert folder name here
this_folder = "WorldExportSupply"
consistent = True
##########
import os
user = {"FIWY6651":"Jonathan", "FFYF6651":"August"}.get(os.getlogin())
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())

starttime = datetime.datetime.now() 

calc_WID = False
digits_instrument = 6
years = range(1995, 2016+1)

CPI = statbank.PRIS112()

# %% Load COMTRADE data (BACI)
df = sal.load_basic_dataset("BACI/BACI.pkl")
BACI = df.copy()
print("Excluding Denmark (DK).")
#Exclude Denmark (iso2 is 'DK') from both destination and origin:
df = df[(df.origin != "DK") & (df.destination != "DK")].copy()
BACI_NON_DK = df.copy()

WES_shift = df.copy().groupby(["AAR", "origin", "hs6"])["shift"].sum().reset_index()
WES_NACE4 = df.copy()[["AAR", "origin", "NACE4", "shift"]].groupby(["AAR", "origin", "NACE4"])["shift"].sum().reset_index()
if calc_WID:
    WID_shift = df.groupby(["AAR", "destination", "hs6"])["shift"].sum().reset_index()

#%% Firm-level shares
presample_product_country = pd.DataFrame(columns=["AAR", "CVRNR", "hs6", "country", "2years"])
shares = {}

trade = "I:/workdata/706651/data/trade/"
baseline_years = range(1994, 2016+1) 

# %%

if calc_WID:
    directions = ["export", "import"]
else:
    directions = ["import"]
if False:
    direction = "import"
    baseline_year = 1995
    single = True

for baseline_year in baseline_years:
    for direction in directions:
        for single in [True, False]:
            if baseline_year < 2016:
                dtypes1 = {"cvrnr":float, "vrd":float, "VARE":str, "land":float}
                dtypes2 = dtypes1.copy()
            elif baseline_year == 2016:
                dtypes1 = {"CVRNR":float, "vrd":float, "VARE":str, "land":float}
                dtypes2 = {"cvrnr":float, "vrd":float, "VARE":str, "land":float}
            elif baseline_year == 2017:
                dtypes1 = {"CVRNR":float, "vrd":float, "VARE":str, "land":float}
                dtypes2 = dtypes1.copy()
            if single:
                print("Year " + str(baseline_year) + ", " + direction + " shares.")
                df = pd.read_csv(trade + direction + str(baseline_year) + ".csv", usecols=list(dtypes1.keys()), dtype=dtypes1)
                #Rename columns
                df.rename({"cvrnr":"CVRNR"}, axis="columns", inplace=True)
                dff = dsfuncs.update_CVRNR(df)
                dff = dff.groupby(["CVRNR", "VARE", "land"])["vrd"].sum().reset_index()
                len(df[~df["CVRNR"].isin(list(dff.CVRNR.unique()))].CVRNR.unique())
            else:
                baseline_year2 = baseline_year - 1
                print("Year " + str(baseline_year) + " and year " + str(baseline_year2) + ", " + direction + " shares.")
                df = pd.read_csv(trade + direction + str(baseline_year) + ".csv", usecols=list(dtypes1.keys()), dtype=dtypes1)
                df.rename({"cvrnr":"CVRNR"}, axis="columns", inplace=True)
                df = dsfuncs.update_CVRNR(df)
                df = df.groupby(["CVRNR", "VARE", "land"])["vrd"].sum().reset_index()
                df2 = pd.read_csv(trade + direction + str(baseline_year2) + ".csv", usecols=list(dtypes2.keys()), dtype=dtypes2)
                df2.rename({"cvrnr":"CVRNR"}, axis="columns", inplace=True)
                df2 = dsfuncs.update_CVRNR(df2)
                df2 = df2.groupby(["CVRNR", "VARE", "land"])["vrd"].sum().reset_index()

                #Rename from cvrnr to CVRNR if the former exists with that spelling (pre 2016)

                #Concatenate flows from the two years
                df = pd.concat([df, df2], ignore_index=True)

            #Rename columns
            df.rename({"vrd":"value", "VARE":"hs6"}, axis="columns", inplace=True)

            #Drop flows where country ('land') is NaN (removes around 20 flows in 2013)
            df = df[~df["land"].isna()].reset_index(drop=True).copy()

            #Merge iso2 country-codes onto data, to prepare for merge with COMTRADE data.
            country_key = pd.read_sas(trade + "input/land_nogle" + ".sas7bdat", encoding="iso-8859-1")
            country_key["LAND_NUM"] = country_key["LAND_NUM"].astype("float")

            df = df.merge(country_key, how="left", left_on="land", right_on="LAND_NUM", indicator=True).rename({"LAND_ALFA":"country"}, axis="columns")
            assert (df["_merge"] == "left_only").sum() == 0, "Some country nums did not have an iso2-code."


            df = df.drop(["land", "LAND_NUM", "LANDENAVN", "_merge"], axis="columns")

            assert df["hs6"].apply(len).unique()[0] == 8, "Some product codes don't have 8 digits"
            df["hs6"] = df["hs6"].apply(lambda x: x[0:digits_instrument])

            #Remove product codes that start with 98 or 99 since these are not 'real' products
            df = df[(df["hs6"].apply(lambda x: x[0:2]) != "99") & (df["hs6"].apply(lambda x: x[0:2]) != "98")].reset_index(drop=True)

            #Remove flows from countries "QU" (Uoplyst) or "QX" (Diskretioneret) or "QV" (Uoplyst land EU) or "QW" (Uoplyst land 3.Land)
            df = df[(df.country != "QU") & (df.country != "QX") & (df.country != "QV") & (df.country != "QW")].reset_index(drop=True)

            df = df.groupby(["CVRNR", "hs6", "country"])["value"].sum().reset_index()

            #Delete zero-flows
            print("There are " + str(len(df[(df["value"] <= 0)])) + " flows with value zero. We delete those.")
            df = df[(df["value"] > 0)].reset_index(drop=True)

            #Save eligible pre-sample products for use in summary statistics:
            if direction == "import":
                df_presample = df[["CVRNR", "hs6", "country"]].copy()
                df_presample["AAR"] = baseline_year

                if single:
                    df_presample_single = df_presample.copy()
                    df_presample_single["2years"] = False
                else:
                    df_presample_double = df_presample.copy()
                    df_presample_double["2years"] = True
                    
                    #Concat with single and store in presample_product_country
                    df_presample_both = pd.concat([df_presample_single, df_presample_double], ignore_index=True)
                    presample_product_country = pd.concat([presample_product_country, df_presample_both], ignore_index=True, sort=False)


            #Calculate firm-totals and merge them onto df 

            firm_total = df.groupby(["CVRNR"])["value"].sum().reset_index().rename({"value":"firm_total"}, axis="columns") 
            df = df.merge(firm_total, how="left", on="CVRNR")

            #Calculate firm-shares
            df["share"] = df["value"] / df["firm_total"]

            assert not (df.groupby(["CVRNR"])["share"].sum().round(5) != 1).any(), "Sum of shares for CVR is not 1 for at least 1"

            #Drop irrelevant columns
            df.drop(["firm_total", "value"], axis="columns", inplace=True)
            if single:
                shares[direction + "_base" + str(baseline_year)] = df.reset_index(drop=True)
            else:
                shares[direction + "_base" + str(baseline_year) + "_" + str(baseline_year2)] = df.reset_index(drop=True)

if consistent:
    sal.save_final_dataset(presample_product_country, "presample_product_country_consistent.pkl")
    sal.save_final_dataset(shares, "ImportShares_consistent.pkl")
else:
    sal.save_final_dataset(presample_product_country, "presample_product_country.pkl")
    sal.save_final_dataset(shares, "ImportShares.pkl")

shares.keys()
# %%
def choose_one_col_not_both(df, columns):
    assert len(columns) == 2

    if columns[0] in df.columns:
        if columns[1] in df.columns:
            raise Exception("Must only use one of '" + columns[0] + "' or '" + columns[1] + "'")
        else:
            return columns[0]
    elif columns[1] in df.columns:
        return columns[1]
    else:
        raise Exception("Either '" + columns[0] + "' or '" + columns[1] +  "' must be present")

def restrict_origins(df, country_codes):
    if "origin" in df.columns:
        col = "origin"
    elif "country" in df.columns:
        col = "country"
    else:
        raise Exception("a column named 'origin' or 'country' does not exist.")
    if isinstance(country_codes, str):
        country_codes = [country_codes]
    elif not isinstance(country_codes, list):
        raise Exception("country_codes must be a string or a list")
    return df[df[col].isin(country_codes)].copy()

def restrict_destinations(df, country_codes):
    if "destination" in df.columns:
        col = "destination"
    else:
        raise Exception("a column named 'destination' or 'country' does not exist.")
    if isinstance(country_codes, str):
        country_codes = [country_codes]
    elif not isinstance(country_codes, list):
        raise Exception("country_codes must be a string or a list")
    return df[df[col].isin(country_codes)].copy()

def aggregate_from_hs6_level(df, hs_level, country_dimension):
    if country_dimension:
        choose_one_col_not_both(df, ["country", "origin"])
    value_col = choose_one_col_not_both(df, ["share", "shift"])

    if hs_level is not 6:
        if "hs" + str(hs_level) in df.columns:
            return df
        else:
            assert all(df["hs6"].apply(lambda x: len(str(x))) == 6), "hs-codes without 6 characters"
            col = "hs" + str(hs_level)
            df[col] = df["hs6"].apply(lambda x: x[0:hs_level])
            df = df.groupby([c for c in df.columns if c not in ["hs6", value_col]])[value_col].sum().reset_index()
            return df
    else:
        return df
        

# %%
def create_WES(instrument_name, shifts, shares, country_dimension=True, hs_level=6):
    #Start by aggregating shares
    assert isinstance(shares, pd.DataFrame)
    assert isinstance(shifts, pd.DataFrame)

    #Aggregate to proper hs-level
    shifts = aggregate_from_hs6_level(shifts, hs_level, country_dimension)
    shares = aggregate_from_hs6_level(shares, hs_level, country_dimension)

    if country_dimension:
        left_on = ["hs" + str(hs_level), "country"]
        right_on = ["hs" + str(hs_level), "origin"]
    else:
        left_on = ["hs" + str(hs_level)]
        right_on = ["hs" + str(hs_level)]

    merged = shares.merge(shifts, how="left", left_on=left_on, right_on=right_on, indicator=True)
    WES = merged[merged["_merge"] == "both"].copy()
    nonmerged = merged[merged["_merge"] == "left_only"].copy()

    WES["WES"] = WES["shift"]
    assert WES["WES"].isna().sum() == 0, "Some WES are nan"
    assert WES["share"].isna().sum() == 0, "Some shares are nan"

    #Fillna implies that if no aggregate trade flow exists, that share will not contribute to the instrument.
    WES = WES.groupby(["AAR", "CVRNR"]).agg({"WES": lambda x: np.average(x, weights=WES.loc[x.index, "share"])}).reset_index()

    #Change the name of the column
    WES.rename(columns={"WES":instrument_name}, inplace=True)
    return (WES, nonmerged)

# %% Rewrite two above cells in a function
instruments = pd.DataFrame(columns=["AAR", "CVRNR"])

print("Constructing instruments (all years at the same time). \n" + \
        "Non-matches between shares (UHDI) and aggregate flows (COMTRADE)\n" + \
        "are ignored, since we use how='inner' in merges.")

#%% Calculate Import penetration for selected groups
Eastern_Europe = masterdata.country_regions("Eastern_Europe")
USetal = masterdata.country_regions("USetal")
ADHPS = masterdata.country_regions("ADHPS")

IP_dict = {}
IP_dict["CN"] = {"origin":["CN", "HK"], "dest":"ROW"}
IP_dict["CN_dUSetal"] = {"origin":["CN", "HK"], "dest":USetal}
IP_dict["CN_dADHPS"] = {"origin":["CN", "HK"], "dest":ADHPS}
IP_dict["EE_USetal"] = {"origin":Eastern_Europe, "dest":USetal}
IP_dict["EE_ADHPS"] = {"origin":Eastern_Europe, "dest":ADHPS}
# %% Create Import penetration instruments
for HS_digit in [6, 4, 2]:
    instruments = pd.DataFrame(columns=["AAR", "HS"+str(HS_digit)])
    for grp in IP_dict:
        if IP_dict[grp]["dest"] == "ROW":
            shifts = WES_shift.copy()
            world_export = WES_shift[["AAR", "shift", "hs6"]].groupby(["hs6","AAR"]).sum().reset_index().copy()
            world_export = aggregate_from_hs6_level(world_export, HS_digit, country_dimension=False).rename(columns={"hs"+str(HS_digit):"HS"+str(HS_digit)})
        elif IP_dict[grp]["dest"] != "ROW":
            shifts = restrict_destinations(BACI_NON_DK.copy(), IP_dict[grp]["dest"])
            shifts = shifts.groupby(["AAR", "origin", "hs6"])["shift"].sum().reset_index()
            world_export = shifts[["AAR", "shift", "hs6"]].groupby(["hs6","AAR"]).sum().reset_index().copy()
            world_export = aggregate_from_hs6_level(world_export, HS_digit, country_dimension=False).rename(columns={"hs"+str(HS_digit):"HS"+str(HS_digit)})
        else:
            print("No destination is specified!")
        shifts_IP_grp = restrict_origins(shifts, IP_dict[grp]["origin"]).copy()        
        shifts_IP_grp_HS = aggregate_from_hs6_level(shifts_IP_grp.copy(), HS_digit, country_dimension=False)
        shifts_IP_grp_HS = shifts_IP_grp_HS[["AAR", "shift", "hs"+str(HS_digit)]].groupby(["AAR", "hs"+str(HS_digit)]).sum().reset_index()
        assert shifts_IP_grp_HS["shift"].isna().sum() == 0, "some HS code already has NaN before merge"
        shifts_IP_grp_HS = shifts_IP_grp_HS.rename(columns={"hs"+str(HS_digit):"HS"+str(HS_digit), "shift":"IP_WES_"+grp})
        shifts_IP_grp_HS = shifts_IP_grp_HS.merge(world_export, how="left", on=["AAR", "HS"+str(HS_digit)])
        shifts_IP_grp_HS["IP_WES_"+grp+"_share"] = shifts_IP_grp_HS["IP_WES_"+grp].fillna(0)/shifts_IP_grp_HS["shift"]
        shifts_IP_grp_HS["IP_WES_"+grp] = shifts_IP_grp_HS["IP_WES_"+grp].fillna(0)
        shifts_IP_grp_HS = shifts_IP_grp_HS.rename(columns={"shift":"FG_"+grp+"_HS"+str(HS_digit)})
        instruments = instruments.merge(shifts_IP_grp_HS, how="outer", on=["AAR", "HS"+str(HS_digit)])
    sal.save_final_dataset(instruments, "IP_instruments_HS"+str(HS_digit)+".pkl")


# %% Create import penetration instruments for NACE4:
instruments = pd.DataFrame(columns=["AAR", "NACE4"])
for grp in IP_dict:
    if IP_dict[grp]["dest"] == "ROW":
        shifts = WES_NACE4.copy()
        world_export = shifts[["AAR", "shift", "NACE4"]].groupby(["NACE4","AAR"]).sum().reset_index().copy()
    elif IP_dict[grp]["dest"] != "ROW":
        shifts = restrict_destinations(BACI_NON_DK.copy(), IP_dict[grp]["dest"])
        shifts = shifts.groupby(["AAR", "origin", "NACE4"])["shift"].sum().reset_index()
        world_export = shifts[["AAR", "shift", "NACE4"]].groupby(["NACE4", "AAR"]).sum().reset_index().copy()
    else:
        print("No destination is specified!")
    shifts_IP_grp = restrict_origins(shifts, IP_dict[grp]["origin"]).copy()        
    shifts_IP_grp_NACE = shifts_IP_grp.copy()
    shifts_IP_grp_NACE = shifts_IP_grp_NACE[["AAR", "shift", "NACE4"]].groupby(["AAR", "NACE4"]).sum().reset_index()
    assert shifts_IP_grp_NACE["shift"].isna().sum() == 0, "some NACE code already has NaN before merge"
    shifts_IP_grp_NACE = shifts_IP_grp_NACE.rename(columns={"shift":"IP_WES_"+grp})
    shifts_IP_grp_NACE = shifts_IP_grp_NACE.merge(world_export, how="left", on=["AAR", "NACE4"])
    shifts_IP_grp_NACE["IP_WES_"+grp+"_share"] = shifts_IP_grp_NACE["IP_WES_"+grp].fillna(0)/shifts_IP_grp_NACE["shift"]
    shifts_IP_grp_NACE["IP_WES_"+grp] = shifts_IP_grp_NACE["IP_WES_"+grp].fillna(0)
    shifts_IP_grp_NACE = shifts_IP_grp_NACE.rename(columns={"shift":"FG_"+grp+"_NACE4"})
    instruments = instruments.merge(shifts_IP_grp_NACE, how="outer", on=["AAR", "NACE4"])
sal.save_final_dataset(instruments, "IP_instruments_NACE4.pkl")

# sal.load_basic_dataset("WorldExportSupply/IP_instruments_NACE4.pkl")
# %% Define total markets:
def import_markets(name, origins, destinations, industry_level="NACE4", BACI=BACI_NON_DK.copy()):
    df =BACI.copy()
    # Restrict origins
    if origins != "ROW":
        df = restrict_origins(df, origins)
    # Restrict destinations
    if destinations != "ROW":
        df = restrict_destinations(df, destinations)
    # Groupby (AAR, NACE4) sum imports
    df = df[["AAR", "hs6", "shift"]].groupby(["AAR", "hs6"]).sum().reset_index()
    df = df.rename(columns={"shift":name+"_market_hs6"})
    return df


# %% Also construct 
df = import_markets("DK_export", "DK", "ROW", BACI=BACI.copy())
sal.save_final_dataset(df, "DK_exports_to_ROW.pkl")

# %% Create variables needed for instruments
for ip_grp in IP_dict.keys():
    df = import_markets(ip_grp, "ROW", IP_dict[ip_grp]["dest"])
    sal.save_final_dataset(df, "world_market_"+ip_grp+".pkl")

df = import_markets("DK", "ROW", ["DK"], BACI=BACI.copy())
sal.save_final_dataset(df, "world_market_DK.pkl")

df = import_markets("CN_DK", ["CN", "HK"], ["DK"], BACI=BACI.copy())
sal.save_final_dataset(df, "world_market_CN_DK.pkl")

df = import_markets("CN_USetal", ["CN", "HK"], USetal, BACI=BACI_NON_DK.copy())
sal.save_final_dataset(df, "world_market_CN_USetal.pkl")

df = import_markets("NMS_DK", Eastern_Europe, ["DK"], BACI=BACI.copy())
sal.save_final_dataset(df, "world_market_NMS_DK.pkl")

df = import_markets("NMS_USetal", Eastern_Europe, USetal, BACI=BACI_NON_DK.copy())
sal.save_final_dataset(df, "world_market_NMS_USetal.pkl")

df = import_markets("NMS_ADHPS", Eastern_Europe, ADHPS, BACI=BACI_NON_DK.copy())
sal.save_final_dataset(df, "world_market_NMS_ADHPS.pkl")

df = import_markets("ROW_USetal", "ROW", USetal, BACI=BACI_NON_DK.copy())
sal.save_final_dataset(df, "world_market_ROW_USetal.pkl")

df = import_markets("CN_ADHPS", ["CN", "HK"], ADHPS, BACI=BACI_NON_DK.copy())
sal.save_final_dataset(df, "world_market_CN_ADHPS.pkl")

df = import_markets("ROW_ADHPS", "ROW", ADHPS, BACI=BACI_NON_DK.copy())
sal.save_final_dataset(df, "world_market_ROW_ADHPS.pkl")

# %%
all_except_CN = list(WES_shift.origin.unique())
all_except_CN.remove("CN")
all_except_CN.remove("HK")

# %% WES regular
shifts = WES_shift.copy()
hs_levels = [6]
nonmerged_all = {}

for hs in hs_levels:
    instruments = pd.DataFrame(columns=["AAR", "CVRNR"])
    nonmerged_all[hs] = []
    for baseline_year in baseline_years:
        for single in [False]: 
            if single:
                base_years = str(baseline_year)
            else:
                print("Year is " + str(baseline_year) + ".")
                base_years = str(baseline_year) + "_" + str(baseline_year - 1)
            instrument, nonmerged = create_WES(instrument_name="WES_" + base_years + "hs" + str(hs), 
                                    shifts=shifts, shares=shares["import_base" + base_years], hs_level=hs)
            instruments = instruments.merge(instrument, on=["AAR", "CVRNR"], how="outer")

            nonmerged_all[hs].append(nonmerged)
    #Save the nonmerged ones
    nonmerged_all[hs] = pd.concat(nonmerged_all[hs]).reset_index(drop=True)
    sal.save_final_dataset(nonmerged_all[hs], "nonmerged_WES_hs" + str(hs) + ".pkl")

if consistent:
    sal.save_final_dataset(instruments, "WES_consistent.pkl")
else:
    sal.save_final_dataset(instruments, "WES.pkl")

# %%WES regular - China excluded  
shifts_noCN = restrict_origins(WES_shift, all_except_CN)
hs_levels = [6]
nonmerged_all = {}
for hs in hs_levels:
    instruments = pd.DataFrame(columns=["AAR", "CVRNR"])
    nonmerged_all[hs] = []
    for baseline_year in baseline_years:
        for single in [False]: 
            if single:
                base_years = str(baseline_year)
            else:
                print("Year is " + str(baseline_year) + ".")
                base_years = str(baseline_year) + "_" + str(baseline_year - 1)
            #Construct the dataframe
            instrument, nonmerged = create_WES(instrument_name="WES_" + base_years + "hs" + str(hs), 
                                    shifts=shifts_noCN, shares=shares["import_base" + base_years], hs_level=hs)
            instruments = instruments.merge(instrument, on=["AAR", "CVRNR"], how="outer")

# sal.save_final_dataset(instruments, "WES_NON_CN.pkl")
if consistent:
    sal.save_final_dataset(instruments, "WES_NON_CN_consistent.pkl")
else:
    sal.save_final_dataset(instruments, "WES_NON_CN.pkl")

# %%
#WES New Member States:
NMS = Eastern_Europe
shifts_NMS = restrict_origins(WES_shift, NMS)
hs_levels = [6]
nonmerged_all = {}
for hs in hs_levels:
    instruments = pd.DataFrame(columns=["AAR", "CVRNR"])
    nonmerged_all[hs] = []
    for baseline_year in baseline_years:
        for single in [False]: 
            if single:
                base_years = str(baseline_year)
            else:
                print("Year is " + str(baseline_year) + ".")
                base_years = str(baseline_year) + "_" + str(baseline_year - 1)
            #Construct the dataframe
            instrument, nonmerged = create_WES(instrument_name="WES_" + base_years + "hs" + str(hs), 
                                    shifts=shifts_NMS, shares=shares["import_base" + base_years], hs_level=hs)
            instruments = instruments.merge(instrument, on=["AAR", "CVRNR"], how="outer")

if consistent:
    sal.save_final_dataset(instruments, "WES_NMS_consistent.pkl")
else:
    sal.save_final_dataset(instruments, "WES_NMS.pkl")

# %%