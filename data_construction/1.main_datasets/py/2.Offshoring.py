##############################################
#               Offshoring
##############################################




# %% Packages
"""
The program computes firm-level measurements of offshoring
"""
# Insert folder name here
this_folder = "Offshoring"
consistent = False
no_export = False
import os
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())

pd.set_option("display.max_rows", 25)
starttime = datetime.datetime.now()
years = range(1995, 2016+1)
# For deflating the nominal quantities (into 2015 prices)
CPI = statbank.PRIS112()
#%% Calculate Narrow Offshoring (NO). Step 1: Identify relevant products. Step 2: Sum imports among these products.
products = {}
all_products_list = []
#offshoring 2
offshoring = pd.DataFrame(columns=["AAR", "CVRNR", "offshoring", "offshoring_2years"])
imports_product_country = pd.DataFrame(columns=["AAR", "CVRNR", "hs6", "country", "import", "D_offshoring", "D_offshoring_2years"])
main_product_export = pd.DataFrame(columns=["AAR", "CVRNR", "hs6", "hs4", "hs2", "double_years"])
trade = "I:/workdata/706651/data/trade/"
sales = "I:/Workdata/706651/data/sales/"
digits_NO = 4
year = 1995
grp = "all"
single = True

# %% Offshoring groups
offshoring_grps = {}
grp = "all"
for grp in ["all", "NMS", "NON_CN"]: #
    offshoring = pd.DataFrame(columns=["AAR", "CVRNR", "offshoring", "offshoring_2years"])
    for year in years:
        print("Offshoring, year " + str(year) + ".")

        for single in [True, False]: 
            print("Exported products (for finding eligible products)")
            if year < 2016:
                dtypes = {"cvrnr":float, "vrd":float, "VARE":str, "land":float}
            else:
                dtypes = {"CVRNR":float, "vrd":float, "VARE":str, "land":float}
            #Relevant products are found on a yearly basis
            df = pd.read_csv(trade + "export" + str(year) + ".csv", usecols=list(dtypes.keys()), dtype=dtypes)
            df.rename({"cvrnr":"CVRNR", "vrd":"export", "VARE":"KN8", "land":"country"}, axis="columns", inplace=True)
            df = dsfuncs.update_CVRNR(df)
            df = df.groupby(["CVRNR", "KN8", "country"]).sum().reset_index()
            if not single:
                #We add the previous year of exported products
                #year2 denotes year t-1
                year2 = year - 1
                if year2 < 2016:
                    dtypes = {"cvrnr":float, "vrd":float, "VARE":str, "land":float}
                else:
                    dtypes = {"CVRNR":float, "vrd":float, "VARE":str, "land":float}
                #Load the data from that year and merge onto original.
                df2 = pd.read_csv(trade + "export" + str(year2) + ".csv", usecols=list(dtypes.keys()), dtype=dtypes)
                df2.rename({"cvrnr":"CVRNR", "vrd":"export", "VARE":"KN8", "land":"country"}, axis="columns", inplace=True)
                df2 = dsfuncs.update_CVRNR(df2)
                df2 = df2.groupby(["CVRNR", "KN8", "country"]).sum().reset_index()
                #Then concatenate the two years
                df = pd.concat([df, df2], ignore_index=True)
            assert (df.KN8.apply(len) != 8).sum() == 0, "At least one product does not have 8 digits (KN8)"

            #Remove products in categories 98 or 99
            df = df[(df.KN8.apply(lambda x: x[0:2]) != "99") & (df.KN8.apply(lambda x: x[0:2]) != "98")].copy()
            df = df[(df.export > 0)]

            hsname = "hs" + str(digits_NO)
            df[hsname] = df["KN8"].apply(lambda x: x[0:digits_NO])
            df["hs2"] = df["KN8"].apply(lambda x: x[0:2])
            df["hs6"] = df["KN8"].apply(lambda x: x[0:6])

            
            # Intermediate step: Calculate main product:
            if grp == "all":
                dff = df.copy()
                mp_df = dff.drop_duplicates("CVRNR")[["CVRNR"]].copy()
                for hs in ["hs2", "hs6", hsname]:
                    hs_df = dff[["CVRNR", "export", hs]].groupby(["CVRNR", hs]).sum().reset_index()
                    hs_df = hs_df.sort_values(by=["CVRNR", "export"], ascending=False)
                    idx = hs_df.groupby("CVRNR")["export"].idxmax()
                    hs_df =  hs_df.loc[idx][["CVRNR", hs]]
                    mp_df = mp_df.merge(hs_df, how="left", on=["CVRNR"])
                mp_df["AAR"] = year
                mp_df["double_years"] = single    
                main_product_export = pd.concat([main_product_export, mp_df], ignore_index=True, sort=True)

            df = df[["CVRNR", hsname, "hs6"]].drop_duplicates()

            print("... and also domestic products.")     
            dtypes = {"jurnr":float, "hs6":str, "vrd":float, "year":float}
            domestic_products = pd.read_csv(sales + "sales_hs6_" + str(year) + ".csv", usecols=list(dtypes.keys()), dtype=dtypes)
            domestic_products.rename(columns={"jurnr":"CVRNR"}, inplace=True)
            domestic_products = dsfuncs.update_CVRNR(domestic_products)
            domestic_products = domestic_products.groupby(["CVRNR", "hs6", "year"]).sum().reset_index()
            if not single and year2 >= 1995:
                #Domestically produced products from previous year
                domestic_products2 = pd.read_csv(sales + "sales_hs6_" + str(year2) + ".csv", usecols=list(dtypes.keys()), dtype=dtypes)
                domestic_products2.rename(columns={"jurnr":"CVRNR"}, inplace=True)
                domestic_products2 = dsfuncs.update_CVRNR(domestic_products2)
                domestic_products = pd.concat([domestic_products, domestic_products2], ignore_index=True)

            #Rename
            domestic_products.rename({"vrd":"sales", "year":"AAR"}, axis="columns", inplace=True)

            #Assume that if a product code has 5 digits, it needs a zero in front
            domestic_products.loc[domestic_products["hs6"].apply(len) == 5, "hs6"] = "0" + domestic_products.loc[domestic_products["hs6"].apply(len) == 5, "hs6"]

            #Check 
            assert (domestic_products["hs6"].apply(len) != 6).sum() == 0, "At least one product does not have 8 digits (KN8)"
            domestic_products = domestic_products[(domestic_products.sales > 0)]

            assert not (domestic_products.hs6.apply(lambda x: x[0:2]) == "98").any(), "Product code 98 is present"
            assert not (domestic_products.hs6.apply(lambda x: x[0:2]) == "99").any(), "Product code 99 is present"

            domestic_products[hsname] = domestic_products["hs6"].apply(lambda x: x[0:digits_NO])
            domestic_products = domestic_products[["CVRNR", hsname, "hs6"]].drop_duplicates()

            if no_export == True:
                df = domestic_products.copy().sort_values(["CVRNR", hsname])
            else:
                df = pd.concat([df, domestic_products], axis=0, ignore_index=True).drop_duplicates().sort_values(["CVRNR", hsname])

            #Relevant products
            if single:
                products["products_" + str(year)] = df
                all_products_list.append(df)
            else:
                products["products_" + str(year) + "_" + str(year2)] = df

            #Imports:
            print("Year " + str(year) + ", imported products (for quantities / offshoring flows).")
            if year < 2016:
                dtypes = {"cvrnr":float, "vrd":float, "VARE":str, "land":float}
            else:
                dtypes = {"CVRNR":float, "vrd":float, "VARE":str, "land":float}

            df = pd.read_csv(trade + "import" + str(year) + ".csv", usecols=list(dtypes.keys()), dtype=dtypes)

            #Rename
            df.rename({"cvrnr":"CVRNR", "vrd":"import", "VARE":"KN8"}, axis="columns", inplace=True)
            df = dsfuncs.update_CVRNR(df)
            df = df.groupby(["CVRNR", "KN8", "land"]).sum().reset_index()
            df["import"] = df["import"] / 1000

            #hs6 code is the first 6 digits of the KN8 code
            df["hs6"] = df["KN8"].apply(lambda x: x[0:6])


            if df.land.isna().sum() > 0:
                print(str(df.land.isna().sum()) + " flows have a missing country. We disregard/delete those flows.")
                df = df[~df.land.isna()].reset_index(drop=True)
                
            #Merge iso2 country-codes onto data
            country_key = pd.read_sas(trade + "input/land_nogle" + ".sas7bdat", encoding="iso-8859-1")
            country_key["LAND_NUM"] = country_key["LAND_NUM"].astype("float")

            df = df.merge(country_key, how="left", left_on="land", right_on="LAND_NUM", indicator=True).rename({"LAND_ALFA":"country"}, axis="columns")
            assert (df["_merge"] == "left_only").sum() == 0, "Some country nums did not have an iso2-code."

            #Country information is now in "country" column, drop rest
            df = df.drop(["land", "LAND_NUM", "LANDENAVN", "_merge"], axis="columns")

            #Assume that if a product code has 5 digits, it needs a zero in front
            assert (df.hs6.apply(len) != 6).sum() == 0, "At least one product code is not of 8 digits"

            #Deflate
            df["import"] = df["import"] / (CPI[year] / 100)

            assert df["import"].isna().sum() == 0, "Nans in imported values"

            # Remove China from offshoring:
            if grp == "all":
                df = df.copy()
            elif grp == "NON_CN":
                df = df[~df["country"].isin(["CN", "HK"])].copy()
            elif grp == "NMS": 
                NMS = ["EE", "LV", "LT", "PL", "CZ", "SK", "HU", "SL", "BG", "RO", "MT", "CY"]
                df = df[df["country"].isin(NMS)].copy()

            #If multiple CVR-hs6-country flows exist, collapse into one value (this implicitly drops KN8 column)
            df = df.groupby(["CVRNR", "hs6", "country"])["import"].sum().reset_index()

            #HS4
            df[hsname] = df["hs6"].apply(lambda x: x[0:digits_NO])

            #Construct a dataframe that preserves the product-country information on each import flow (df2)
            #Only interested in firms within population:
            #Firms without import flows get nans here (we do right merge here (to get these nans), above it was an inner merge)
            df2 = df.copy()

            #Add year column
            df2["AAR"] = float(year)

            #Replace nans in imports with zeros because that's essentially what they are
            df2.loc[df2.loc[:, "import"].isna(), "import"] = 0

            if single:
                single_df2 = df2.merge(products["products_" + str(year)][["CVRNR", hsname]].drop_duplicates(), how="left", on=["CVRNR", hsname], indicator="D_offshoring")
                single_df2["D_offshoring"].replace({"left_only":False, "both":True}, inplace=True)
            else:
                double_df2 = df2.merge(products["products_" + str(year) + "_" + str(year2)][["CVRNR", hsname]].drop_duplicates(), how="left", on=["CVRNR", hsname], indicator="D_offshoring_2years")
                double_df2["D_offshoring_2years"].replace({"left_only":False, "both":True}, inplace=True)

                assert len(single_df2) == len(double_df2), "Not the same number of rows in single_df2 and double_df2."

                both_df2 = single_df2.merge(double_df2[["CVRNR", "hs6", "country", "D_offshoring_2years"]], how="outer", on=["CVRNR", "hs6", "country"])
                assert len(single_df2) == len(both_df2), "outer merge created rows unintentionally"

                if hsname != "hs6":
                    both_df2.drop(columns=hsname, inplace=True)
                
                if grp == "all":
                #Combine this iteration (year) with the other years in a single dataframe
                    imports_product_country = pd.concat([imports_product_country, both_df2], ignore_index=True, sort=False)


            #This collapses the data again: Used when the quantity of offshoring only is the object of interest
            df = df.groupby(["CVRNR", hsname])["import"].sum().reset_index()

            #inner join, so only count flows that are also a product being sold
            if single:
                merged = df.merge(products["products_" + str(year)][["CVRNR", hsname]].drop_duplicates(), how="inner", on=["CVRNR", hsname], indicator=True)
            else:
                merged = df.merge(products["products_" + str(year) + "_" + str(year2)][["CVRNR", hsname]].drop_duplicates(), how="inner", on=["CVRNR", hsname], indicator=True)

            merged["AAR"] = float(year)

            if single:
                single_df = merged.groupby(["AAR", "CVRNR"])["import"].sum().reset_index().rename({"import":"offshoring"},\
                                        axis="columns")
            else:
                double_df = merged.groupby(["AAR", "CVRNR"])["import"].sum().reset_index().rename({"import":"offshoring_2years"},\
                                        axis="columns")
                both_offshoring = single_df.merge(double_df, how="outer", on=["AAR", "CVRNR"])

                assert not both_offshoring.CVRNR.duplicated().any(), "Duplicated CVRs after merging"

                #Then concatenate with other years by adding to full dataframe
                offshoring = pd.concat([offshoring, both_offshoring], ignore_index=True)
    offshoring_grps[grp] = offshoring

# %% Merge df's in offshoring_grp dict to one dataframe
offshoring = offshoring_grps["all"].copy()
for grp in ["NMS", "NON_CN"]:
    offshoring = offshoring.merge(offshoring_grps[grp], how="left", on=["AAR","CVRNR"], suffixes=("", "_"+grp))

#%% Save the dataframe that stores the products produced by a firm
all_products = pd.concat(all_products_list, sort=True).reset_index(drop=True)
all_products = all_products.drop_duplicates()

# %% Save
sal.save_final_dataset(main_product_export, "main_product_export.pkl")
sal.save_final_dataset(imports_product_country, "imports_product_country.pkl")
sal.save_final_dataset(all_products, "all_products.pkl")
if consistent: 
    if no_export:
        sal.save_final_dataset(offshoring, "offshoring_consistent_sales.pkl")
    else:
        sal.save_final_dataset(offshoring, "offshoring_consistent.pkl")
else: 
    sal.save_final_dataset(offshoring, "offshoring.pkl")

# %% Create offshoring with all products ever sold or exported by firm

for grp in ["all", "NMS", "NON_CN"]: #
    offshoring = pd.DataFrame(columns=["AAR", "CVRNR", "offshoring_allyears"])
    for year in years:
        #Imports:
        print("Year " + str(year) + ", imported products (for quantities / offshoring flows).")
        if year < 2016:
            dtypes = {"cvrnr":float, "vrd":float, "VARE":str, "land":float}
        else:
            dtypes = {"CVRNR":float, "vrd":float, "VARE":str, "land":float}        df = pd.read_csv(trade + "import" + str(year) + ".csv", usecols=list(dtypes.keys()), dtype=dtypes)

        #Rename
        df.rename({"cvrnr":"CVRNR", "vrd":"import", "VARE":"KN8"}, axis="columns", inplace=True)
        df = dsfuncs.update_CVRNR(df)
        df = df.groupby(["CVRNR", "KN8", "land"]).sum().reset_index()
        #Measure in 1000s
        df["import"] = df["import"] / 1000

        #hs6 code is the first 6 digits of the KN8 code
        df["hs6"] = df["KN8"].apply(lambda x: x[0:6])


        if df.land.isna().sum() > 0:
            print(str(df.land.isna().sum()) + " flows have a missing country. We disregard/delete those flows.")
            df = df[~df.land.isna()].reset_index(drop=True)
            
        #Merge iso2 country-codes onto data
        country_key = pd.read_sas(trade + "input/land_nogle" + ".sas7bdat", encoding="iso-8859-1")
        country_key["LAND_NUM"] = country_key["LAND_NUM"].astype("float")

        df = df.merge(country_key, how="left", left_on="land", right_on="LAND_NUM", indicator=True).rename({"LAND_ALFA":"country"}, axis="columns")
        assert (df["_merge"] == "left_only").sum() == 0, "Some country nums did not have an iso2-code."

        #Country information is now in "country" column, drop rest
        df = df.drop(["land", "LAND_NUM", "LANDENAVN", "_merge"], axis="columns")

        #Assume that if a product code has 5 digits, it needs a zero in front
        assert (df.hs6.apply(len) != 6).sum() == 0, "At least one product code is not of 8 digits"

        #Deflate
        df["import"] = df["import"] / (CPI[year] / 100)

        assert df["import"].isna().sum() == 0, "Nans in imported values"

        # Remove China from offshoring:
        if grp == "all":
            df = df.copy()
        elif grp == "NON_CN":
            df = df[~df["country"].isin(["CN", "HK"])].copy()
        elif grp == "NMS": 
            NMS = ["EE", "LV", "LT", "PL", "CZ", "SK", "HU", "SL", "BG", "RO", "MT", "CY"]
            df = df[df["country"].isin(NMS)].copy()

        #If multiple CVR-hs6-country flows exist, collapse into one value (this implicitly drops KN8 column)
        df = df.groupby(["CVRNR", "hs6", "country"])["import"].sum().reset_index()

        #HS4
        df[hsname] = df["hs6"].apply(lambda x: x[0:digits_NO])

        #Construct a dataframe that preserves the product-country information on each import flow (df2)
        #Only interested in firms within population:
        #Firms without import flows get nans here (we do right merge here (to get these nans), above it was an inner merge)
        df2 = df.copy()

        #Add year column
        df2["AAR"] = float(year)

        #Replace nans in imports with zeros because that's essentially what they are
        df2.loc[df2.loc[:, "import"].isna(), "import"] = 0


        all_df2 = df2.merge(all_products.drop_duplicates(), how="left", on=["CVRNR", hsname], indicator="D_offshoring")
        all_df2["D_offshoring"].replace({"left_only":False, "both":True}, inplace=True)

        #This collapses the data again: Used when the quantity of offshoring only is the object of interest
        df = df.groupby(["CVRNR", hsname])["import"].sum().reset_index()

        #inner join, so only count flows that are also a product being sold
        merged = df.merge(all_products[["CVRNR", hsname]].drop_duplicates(), how="inner", on=["CVRNR", hsname], indicator=True)
        merged["AAR"] = float(year)

        all_df = merged.groupby(["AAR", "CVRNR"])["import"].sum().reset_index().rename({"import":"offshoring_allyears"},\
                                    axis="columns")
        #Then concatenate with other years by adding to full dataframe
        offshoring = pd.concat([offshoring, all_df], ignore_index=True)
    offshoring_grps[grp] = offshoring

offshoring = offshoring_grps["all"].copy()
for grp in ["NMS", "NON_CN"]:
    offshoring = offshoring.merge(offshoring_grps[grp], how="left", on=["AAR","CVRNR"], suffixes=("", "_"+grp))
sal.save_final_dataset(offshoring, "offshoring_consistent_all.pkl")

#%% Alternative method to construct offshoring_allyears, using the original import_product_country dataframe
imports_products_country = sal.load_basic_dataset("Offshoring/imports_product_country.pkl")
#%%