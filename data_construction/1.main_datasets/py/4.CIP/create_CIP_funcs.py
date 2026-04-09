##############################################
#               CIP
##############################################




# %% Import packages
##########
# Insert folder name here
this_folder = "ChineseImportCompetition"
##########
import os
consistent = True
user = {"FIWY6651":"Jonathan", "FFYF6651":"August"}.get(os.getlogin())
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())

def load_yearly_dataset(path, prefix, year, suffix="", insert_year=True, usecols=None):
    df = pd.read_csv(path + "/" + prefix + str(year) + suffix.replace(".csv", "") + ".csv", usecols=usecols)
    if insert_year:
        df["AAR"] = year
    return df

def load_all_yearly_datasets(path, prefix, years, suffix="", insert_year=True, f_to_apply_to_df=None, usecols=None):
    data_files = []
    for year in years:
        print(f"Loading year: {year}.")
        if isinstance(usecols, dict):
            if year in usecols.keys():
                columns = usecols[year]
            else:
                columns = usecols["rest"]
        elif isinstance(usecols, list):
            columns = usecols
        else:
            columns = None
        df = load_yearly_dataset(path, prefix, year, suffix, insert_year=insert_year, usecols=columns)
        df = f_to_apply_to_df(df)
        data_files.append(df)
    return data_files


def old_hs6_finalgood_imports():
    for HS_digit in [6]:
        import_df = pd.DataFrame(columns=["AAR", "HS"+str(HS_digit), "land"])
        for grp in ["all_sectors", "outside_manufacturing"]:
            df = import_dct[grp].copy()
            print("Level of HS products is " + str(HS_digit))
            df["HS"+str(HS_digit)] = df.apply(lambda x: str(x["VARE"])[0:HS_digit], axis = 1)
            df = df[["HS"+str(HS_digit), "land", "AAR", "vrd"]].groupby(["HS"+str(HS_digit), "land", "AAR"]).sum().reset_index()
            if grp == "ALL":
                df = df.rename(columns={"vrd":"vrd_ALL"})
            import_df = import_df.merge(df, how="outer", on=["AAR", "HS"+str(HS_digit), "land"])
            if consistent:
                sal.save_final_dataset(import_df, "FinalGoodImports_HS"+str(HS_digit)+"_consistent.pkl")
            else:
                sal.save_final_dataset(import_df, "FinalGoodImports_HS"+str(HS_digit)+".pkl")

            # Also create total flows:
        all_imports["HS"+str(HS_digit)] = (
            import_df[["vrd", "vrd_ALL",  "AAR", "HS"+str(HS_digit)]]
            .groupby(["AAR", "HS"+str(HS_digit)])
            .sum()
            .reset_index()
        )