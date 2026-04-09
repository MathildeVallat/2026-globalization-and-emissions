##############################################
#               Energi
##############################################



""" Functions for calculating emissions from ENERGI register"""

# %% Modules
##########
this_folder = "ChineseImportCompetition"
##########
import os
user = {"FIWY6651":"Jonathan", "FFYF6651":"August"}.get(os.getlogin())
user = "Jonathan"
os.chdir("I:/Workdata/706651/users/" + user + "/Projects/TradeAndEmissions/data_construction/" + this_folder + "/code")
exec(open("../../../pyfuncs/packages.py").read())
#%% Functions
def agg_with_map(df, aggmap, print_untouched=True):
    """docstring"""
    for key in aggmap.keys():
        if key not in df.columns:
            print("Column " + key + " is not in the dataframe. Aggregation will not use it.")

    touched_columns = []

    #Use map
    finals = list(set(val for val in aggmap.values()))

    for final in finals:
        cols = [col for col in aggmap.keys() if aggmap[col] == final and col in df.columns]
        df[final] = df[cols].sum(axis=1)
        touched_columns = touched_columns + cols

    df.drop([col for col in touched_columns if col not in aggmap.values()], axis="columns", inplace=True)

    untouched_columns = [col for col in df.columns if col not in touched_columns and col not in finals]
    if print_untouched:
        print("Untouched columns were:")
        print(untouched_columns)

    return df

# %% Calculate excel spreadsheet 
def calculate_emissions_coefs():
    #Definitions
    drop_from_energy = [
        "Bioolie", "Varmepumper", "Vindkraft", "Vandkraft", 
        "Solkraft", "Solvarme", "Geotermi", "Halm", "Brænde", "Brunkulsbriketter", 
        "Fuelolie, bunkring af dansk opererede skibe i udlandet", "Flybenzin", "Jetpetroleum", 
        "Jetpetroleum, bunkring af dansk opererede fly i udlandet", "JP4", "LVN",
        "Råolie", "Halvfabrikata", "Petroleum", "Orimulsion", "Naturgas 1, Nordsø og import", 
        "Motorbenzin, blyholdig", "LPG_transport", 
        "Diesel", "Diesel, bunkring af danske opererede køretøjer i udlandet", 
    ] 

    agg_energymat = {
        "Skovflis":"TRAEAFFALD",
        "Træpiller":"TRAEPILLER",
        "Affald,  ikke-bionedbrydeligt":"AFFALD",
        "Affald, bionedbrydeligt":"AFFALD", 
        "Naturgas 2, storbrugere og eksport":"NATURGAS",
        "Naturgas 3 til erhverv og husholdninger":"NATURGAS",
        "Motorbenzin, farvet":"MOTORBENZIN",
        "Motorbenzin, blyfri":"MOTORBENZIN", 
        "LPG":"LPG", 
        "Fyringsgasolie":"GASDIESEL", 
        "Fuelolie":"FUELOLIE",
        "Spildolie":"SPILDOLIE",
        "Petroleumskoks":"PETROL",
        "Kul":"STENKUL",
        "Koks":"KOKS",
        "Træaffald":"TRAEAFFALD",
        "Biogas":"BIOGAS",
        "Bygas":"BYGAS",
        "Raffinaderigas":"RAFFINADERIGAS",
        "El":"EL_FJERNVARME",
        "Fjernvarme":"EL_FJERNVARME"
    }

    agg_emissionmat = {
        "col03":"RAFFINADERIGAS",
        "col04":"LPG",
        "col07":"MOTORBENZIN",
        "col08":"MOTORBENZIN", 
        "col15":"GASDIESEL",
        "col18":"FUELOLIE",
        "col20":"SPILDOLIE",
        "col21":"PETROL",
        "col24":"NATURGAS",
        "col25":"NATURGAS",
        "col26":"STENKUL",
        "col27":"KOKS",
        "col29":"AFFALD", #not bio
        "col30":"AFFALD", #bio-degradable
        "col38":"TRAEAFFALD", 
        "col39":"TRAEPILLER", 
        "col40":"TRAEAFFALD",
        "col41":"BIOGAS",
        "col48":"BYGAS",
        "col46":"EL_FJERNVARME",
        "col47":"EL_FJERNVARME"
    }
    years = range(1990, 2016+1)
    pollutants = ["CO2", "CO", "CH4", "N2O", "NH3", "NMVOC", "NOX", "PM10", "PM2_5", "SO2", "CO2ubio"]
    #%% Loop over years and pollutants
    year = years[0]
    pol = pollutants[0]
    inf_values = []
    for year in years:
        print("Year is " + str(year) + ".")
        path = "H:/workdata/706651/Data og programmer fra 707292/Emissionsmatricer/"
        energy = pd.read_excel(path + "energianvedelse_" + str(year) + ".xlsx", skiprows=2, convert_float=False).rename({"Unnamed: 0":"branche", "Unnamed: 1":"AAR"}, axis="columns")

        ##Pick only rows where the industry column starts with numbers (those are the sector codes)
        #Rename into NR117
        energy.rename({"branche":"NR117"}, axis="columns", inplace=True)

        #Pick rows of the form [sector_num Sector_name]
        energy = energy[energy["NR117"].str.match("^[0-9]+")].copy()

        #Take only the sector number, discard the name
        energy["NR117"] = energy["NR117"].str.split(" ", n=1, expand=True)[0]

        #Pick industries above 06 and below 33 (NACE2), this means industrial sector and natural resource extraction
        rows = energy["NR117"].apply(lambda x: True if ((float(x[0:2]) >= 6) and (float(x[0:2]) <= 33)) else False)
        energy = energy[rows].reset_index(drop=True)

        energy.drop(drop_from_energy + ["AAR"], axis="columns", inplace=True)
        energy = agg_with_map(energy, agg_energymat, print_untouched=False)

        #Reshuffle columns after setting NR117 as index:
        energy = energy.set_index("NR117")[sorted(list(energy.columns[1:]))]

        #Convert numbers from integers to floats
        energy = energy.astype(float)

        # Save energy-matrix.
        sal.save(energy.reset_index(), "energy_" + str(year) + ".csv", folder="intermediate_data")

        #Then find emissions:
        emiscoefs = []

        for pol in pollutants:
            print("Pollutant is " + pol + ".")

            #Load emission matrix
            emission = pd.read_excel(path + "Brancheemission_" + pol + str(year) + ".xlsx", convert_float=False)

            #Rename process emissions and the sector code:
            emission.rename({"_TEMA":"OUTPUT_EMIS", "brch":"NR117"}, axis="columns", inplace=True)

            #Restrict the industries to be above 06 and below 33:
            #Pick rows of the form [sector_num Sector_name]
            emission = emission[emission["NR117"].str.match("^[0-9]{6}")].copy()
            emission = emission[emission["NR117"].apply(lambda x: True if ((float(x[0:2]) >= 6) and (float(x[0:2]) <= 33)) else False)].reset_index(drop=True)

            #Distribute energy residual between all energy goods in proportion to their existing emissions:
            emission["emissions_total"] = emission[[col for col in emission.columns if re.search("^col[0-9]{2}$", col)]].sum(axis=1)
            emission["residuals"] = emission[["Energiresidual", "Vejresidual", "Biomasseresidual"]].sum(axis=1)
            emission[["residuals", "emissions_total"] + [col for col in emission.columns if re.search("^col[0-9]{2}$", col)]].transform(lambda x: x + (x/x["emissions_total"]) * x["residuals"], axis=1)

            #Drop residuals and the temporary "emissions_total":
            emission.drop(["residuals", "Energiresidual", "Vejresidual", "Biomasseresidual", "emissions_total"], axis="columns", inplace=True)

            #Aggregate
            emission = agg_with_map(emission, agg_emissionmat, print_untouched=False)

            if pol == "CO2ubio":
                #Insert the indirect emissions for EL and FJERNVARME (EL_FJERNVARME) 
                # here (from StatBank DRIVHUS2)     
                df = statbank.DRIVHUS2(biomass="without")
                assert (df["NR117"] == emission["NR117"]).all()
                emission["EL_FJERNVARME"] = df.loc[:, str(year)]

            #Drop remaining colXX columns as well as trans and brchtekst:
            emission.drop(["trans", "brchtekst"] + [col for col in emission.columns if re.search("^col[0-9]{2}$", col)], axis="columns", inplace=True)

            #Reshuffle columns (except NR117, keep that as first column):
            emission = emission[["NR117"] + sorted(list(emission.columns[2:])) + ["OUTPUT_EMIS"]]

            #Convert industry columns to indexes
            emission.set_index("NR117", inplace=True)

            #Change data type to float
            emission = emission.astype(float)

            #If emissions are below 1 ton (0.001), set to zero
            #This fixes many problems with positive emissions and no energy use.
            emission[emission.abs() < 0.001] = 0


            #Now, make sure the energy matrix and the emission matrix are similar, so we can start calculating emission coefficients.        
            #We check if the industries (rows) and columns are the same 
            assert (emission.index == energy.index).all(), "Industries are not the same"
            assert (energy.columns == emission.columns[:-1]).all(), "Energy goods are not the same"
            assert emission.columns[-1] == "OUTPUT_EMIS", "Output_emis is not the last column of emission"
            assert (emission.drop("OUTPUT_EMIS", axis="columns").dtypes == energy.dtypes).all(), "Data types do not align"
            assert (emission < 0).sum().sum() == 0, "Negative emissions in at least one sector"
            assert (energy < 0).sum().sum() == 0, "Negative energy use in at least one sector"  

            if ("CO2" in pol) and (year >= 1995) and (year <= 2016):
                industry_ems = emission.copy()
                industry_ems.reset_index("NR117", inplace=True)
                sal.save(industry_ems, pol + "_matrices_agg_" + str(year) + ".csv")

            # Calculate the emission coefficents, by division
            emiscoef = pd.concat([emission.drop("OUTPUT_EMIS", axis="columns")/energy, emission[["OUTPUT_EMIS"]]], axis=1)
                
            # Check for inf values. inf means that there are emissions without energy use, alerting a potential error
            
            for col in emiscoef.columns:
                if np.isinf(emiscoef[col]).any():
                    industries = list(emiscoef[np.isinf(emiscoef[col])].index)
                    inf_values.append(str(year) + ", " + pol + ", " + col + ", industries: " + ", ".join(industries))


            #Replace nan (zero divided by zero) to 0 and reset index so that NR117 becomes a column again
            emiscoef = emiscoef.fillna(0).reset_index()
            
            emiscoefs.append(emiscoef)

        #Save
        sal.save(emiscoefs, "emiscoef_" + str(year) + ".xlsx", folder="intermediate_data", sheet_names=pollutants)

    if inf_values:
        raise Exception("Some columns contain emissions without corresponding energy use: \n" + "\n".join(inf_values))

#%% We use spreadsheets to construct a full dataframe with a (year, sector, fuel) multiindex and the emission coefficient as value (1 column only)


def construct_coefs(years=range(1990, 2016+1), save_to_disk=False):
    """ Construct emission coefficient object from spreadsheets"""
    print("Calculating emission coefficients.")

    coefs = pd.DataFrame(columns=["AAR", "NR117", "Pollutant", "Fuel", "Coef"])
    pollutants = ["CO2", "CO", "CH4", "N2O", "NH3", "NMVOC", "NOX", "PM10", "PM2_5", "SO2", "CO2ubio"]

    for year in years:
        print("Year: " + str(year) + ".")

        sheet_dict = pd.read_excel(os.getcwd() + "/../intermediate_data/emiscoef_" + str(year) + ".xlsx", sheet_name=None)

        for pol in pollutants:
            df = sheet_dict[pol]
            df["AAR"] = year
            df["Pollutant"] = pol
            df = pd.melt(df, id_vars=["AAR", "NR117", "Pollutant"], var_name="Fuel", value_name="Coef")
            
            coefs = pd.concat([coefs, df])

    coefs = coefs.set_index(["AAR", "NR117", "Pollutant", "Fuel"], verify_integrity=True)
    if save_to_disk:
        sal.save(coefs, "coefs.xlsx", folder="intermediate_data")
    return coefs


# %%
def get_fuel_names_dict(check_missing=False):
    """Constructs fuel names, i.e. dictionary from F123 codes to actual fuel names, e.g. AFFALD"""

    #Note: PETROL refers to PETROLEUMSKOKS but DST chose to name it PETROL in the variable name.
    fuel_names = {
        "F111":"STENKUL",
        "F112":"STENKUL_minbe",
        "F113":"STENKUL_lager",
        "F114":"STENKUL_kr",
        "F131":"KOKS",
        "F132":"KOKS_minbe",
        "F133":"KOKS_lager",
        "F134":"KOKS_kr",
        "F141":"TRAEAFFALD",
        "F142":"TRAEAFFALD_minbe",
        "F143":"TRAEAFFALD_lager",
        "F144":"TRAEAFFALD_kr",
        "F151":"AFFALD",
        "F152":"AFFALD_minbe",
        "F153":"AFFALD_lager",
        "F154":"AFFALD_kr",
        "F158":"EGEN_PROD_AFFALD",
        "F161":"HALM",
        "F162":"HALM_minbe",
        "F163":"HALM_lager",
        "F171":"TRAEPILLER",
        "F174":"TRAEPILLER_kr",
        "F211":"MOTORBENZIN",
        "F212":"MOTORBENZIN_minbe",
        "F213":"MOTORBENZIN_lager",
        "F214":"MOTORBENZIN_kr",
        "F221":"MOTORBENZIN",
        "F222":"MOTORBENZIN_minbe",
        "F223":"MOTORBENZIN_lager",
        "F224":"MOTORBENZIN_kr",
        "F231":"MOTORBENZIN",
        "F232":"MOTORBENZIN_minbe",
        "F233":"MOTORBENZIN_lager",
        "F234":"MOTORBENZIN_kr",
        "F241":"GASDIESEL",
        "F242":"GASDIESEL_minbe",
        "F243":"GASDIESEL_lager",
        "F244":"GASDIESEL_kr",
        "F251":"FUELOLIE",
        "F252":"FUELOLIE_minbe",
        "F253":"FUELOLIE_lager",
        "F254":"FUELOLIE_kr",
        "F261":"SPILDOLIE",
        "F262":"SPILDOLIE_minbe",
        "F263":"SPILDOLIE_lager",
        "F264":"SPILDOLIE_kr",
        "F311":"AUTOGAS",
        "F312":"AUTOGAS_minbe",
        "F313":"AUTOGAS_lager",
        "F314":"AUTOGAS_kr",
        "F321":"LPG",
        "F322":"LPG_minbe",
        "F323":"LPG_lager",
        "F324":"LPG_kr",
        "F331":"BYGAS",
        "F332":"BYGAS_minbe",
        "F333":"BYGAS_lager",
        "F334":"BYGAS_kr",
        "F341":"BIOGAS",
        "F342":"BIOGAS_minbe",
        "F343":"BIOGAS_lager",
        "F344":"BIOGAS_kr",
        "F411":"EL",
        "F414":"EL_kr",
        "F421":"EGEN_PROD_EL",
        "F431":"EL",
        "F432":"SALG_TIL_NET_EL",
        "F434":"SALG_TIL_NET_EL_kr",
        "F481":"FJERNVARME",
        "F484":"FJERNVARME_kr",
        "F881":"EGEN_PROD_FJERNVARME",
        "F891":"FJERNVARME",
        "F892":"SALG_TIL_NET_FJERNVARME",
        "F894":"SALG_TIL_NET_FJERNVARME_kr",
        "F898":"OVERSKUDSVARME",
        "F941":"PETROL",
        "F942":"PETROL_minbe",
        "F943":"PETROL_lager",
        "F944":"PETROL_kr",
        "F951":"NATURGAS",
        "F952":"NATURGAS_minbe",
        "F953":"NATURGAS_lager",
        "F954":"NATURGAS_kr",
        "F961":"RAFFINADERIGAS",
        "F962":"RAFFINADERIGAS_minbe",
        "F963":"RAFFINADERIGAS_lager",
        "F964":"RAFFINADERIGAS_kr"
    }

    if check_missing:
        varlist = pd.read_excel("I:\Workdata\706651\Projects\TradeAndEmissions\Data\input/Variabeloversigt 1995-2009.xls", sheet_name="Variabelliste")
        varlist = varlist[["Variable", "Label", "Produkt", "Type2"]].applymap(lambda x: str(x).upper()).drop_duplicates()
        fuel_codes = varlist["Variable"].apply(lambda x: re.match("^(F|f)[0-9]{3}", x).group(0) if bool(re.match("^(F|f)[0-9]{3}", x)) else np.nan)
        fuel_codes = pd.DataFrame(fuel_codes).drop_duplicates()["Variable"]

        remaining_fuels = []

        for index, fuel_code in fuel_codes.items():
            if not fuel_code in list(fuel_names.keys()):
                print(varlist.loc[index, "Variable"])
                print("is")
                print(varlist.loc[index, "Label"] + " and " +  varlist.loc[index, "Produkt"] + ".\n\n")
                remaining_fuels.append(fuel_code)


        print(remaining_fuels)
    fuel_names = pd.DataFrame.from_dict(fuel_names, orient="index", columns=["Fuel_name"])
    return fuel_names


#%%
