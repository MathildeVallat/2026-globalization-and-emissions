#########################
#   PYTHON FUNCTIONS
#########################


""" This script collects masterdata for using microdata. Examples include NAC2 industry names """
import pandas as pd
import numpy as np

def NACE2_names(manufacturing_only=True):
    """ Construct a dictionary from NACE2 codes to NACE2 names """
    if manufacturing_only:
        NACE2_names = {
            10:"Food Products",
            11:"Beverages",
            12:"Tobacco",
            13:"Textiles",
            14:"Wearing Apparel",
            15:"Leather",
            16:"Wood",
            17:"Paper",
            18:"Media Printing",
            19:"Coke and Refined Petrolium",
            20:"Chemicals",
            21:"Pharmaceuticals",
            22:"Rubber and Plastic",
            23:"Non-Metallic Mineral",
            24:"Basic Metals",
            25:"Metal Products",
            26:"Electronic Products",
            27:"Electrical Equipment",
            28:"Machinery",
            29:"Motor Vehicles",
            30:"Other Transportation",
            31:"Furniture",
            32:"Other",
            33:"Machine Service"
        }
    return NACE2_names

def NR117_names(NR117_only=True):
    """ Construct a dictionary from NR117 codes to NR117 names """
    if NR117_only:
        NR117_names = {
            100010:"Production of meat",
            100020:"Production of fish",
            100030:"Manufacture of dairy products",
            100040:"Manufacture of bakery products",
            100050:"Other manufacture of food",
            110000:"Manufacture of beverages",
            120000:"Manufacture of tobacco products",
            130000:"Manufacture of textiles",
            140000:"Manufacture of wearing apparel",
            150000:"Manufacture of footwear etc.",
            160000:"Manufacture of wood etc.",
            170000:"Manufacture of paper etc.",
            180000:"Printing etc.",
            190000:"Oil refinery etc.",
            200010:"Manufacture of basic checmicals",
            200020:"Manufacture of paints, soap, etc",
            210000:"Pharmaceuticals",
            220000:"Manufacture of rubber etc.",
            230010:"Manufacture of glass etc.",
            230020:"Manufacture of concrete etc.",
            240000:"Manufacture of basic metals",
            250000:"Manufacture of fabricated metal",
            260010:"Manufacture of computers, etc.",
            260020:"Manufacture of other electronics",
            270010:"Manufacture of motors, etc.",
            270020:"Manufacture of wires, cables",
            270030:"Manufacture of household appl. etc.",
            280010:"Manufacture of engines etc.",
            280020:"Manufacture of other machinery",
            290000:"Mf. of motor vehicles etc.",
            300000:"Mf. of ships, transport equip.",
            310000:"Manufacture of furniture",
            320010:"Manufacture ofmed. instruments",
            320020:"Manufacture of toys, etc.",
            330000:"Repair, inst of machinery etc.",
        }
    return NR117_names

def variable_names(var):
    variable_names = {
        "OMS":"sales",
        "offshoring":"offshoring",
        "AAR":"year",
        "CO2_PRTR":"CO2 (PRTR)",
        "CO2_ETS": "CO2 (ETS)",
        "CO2_PRTR_prio_int": "CO2p int.",
        "EMS_ENERGI_CO2":"CO2",
        "EMS_fuels_CO2":"CO2-F.",
        "EMS_ENERGI_CO2_int":"CO2 intensity",
        "EMS_ENERGI_CO2_VTV_int": "CO2-B VA. int.",
        "EMS_fuels_CO2_int":"CO2-F. int.",
        "GF_VTV":"value-added",
        "KAPITAL":"capital",
        "KAP_emp_ratio":"capital-labor ratio",
        "MS_OMS":"MS",
        "MVRD":"imports",
        "XVRD":"exports",
        "employment":"employment",
        "offshoring_2years":"offshoring",
        "offshoring_2years_NON_CN":"Off. -CN",
        "extensive_margin":"ext. margin",
        "initNACE2":"Industry",
        "IndxYear":"Industry x Year",
        "IP_HS2_CN": "IP. CN (HS2, FG)",
        "IP_HS4_CN": "IP. CN (HS4, FG)",
        "IP_NACE4_CN": "IP. CN (NACE4, FG)",    
        "IP_HS2_CN_ALL": "IP. CN (HS2, All)",
        "IP_HS4_CN_ALL": "IP. CN (HS4, All)",
        "IP_NACE4_CN_ALL": "IP. CN (NACE4, All)",
        "IP_HS2_EE": "Imp. Pen. EE (HS2)",
        "IP_HS4_EE": "Imp. Pen. EE. (HS4)",
        "IP_WES_HS2_CN_share": "CN-WES (HS2)",
        "IP_WES_HS4_CN_share": "CN-WES (HS4)",
        "IP_WES_HS2_EE_share": "EE-WES (HS2)",
        "IP_WES_HS4_EE_share": "EE-WES (HS4)",
        "IP_WES_HS2_CN_dUSetal_share": "CN-US+ (HS2)",
        "IP_WES_HS4_CN_dUSetal_share": "CN-US+ (HS4)",
        "WES_2years_NON_CN": "WES",
        "pct_change_IP_HS2_CN":"Rel. Change IP-CN (HS2)",
        "pct_change_IP_HS4_CN":"Rel. Change IP-CN (HS4)",
        "pct_change_IP_NACE4_CN":"Rel. Change IP-CN (NACE4)",
        "pct_change_FG_CN_dADHPS_HS2":"Rel. Change IP-CN-ADHPS (HS2)",
        "pct_change_FG_CN_dADHPS_HS4":"Rel. Change IP-CN-ADHPS (HS4)",
        "FG_CN_HS2":"CN-EX-ROW (HS2)",
        "FG_CN_dUSetal_HS2":"CN-EX-US+ (HS2)",
        "FG_CN_dADHPS_HS2":"CN-EX-ADHPS (HS2)",        
        "FG_CN_HS4":"CN-EX-ROW (HS4)",
        "FG_CN_dUSetal_HS4":"CN-EX-US+ (HS4)",
        "FG_CN_dADHPS_HS4":"CN-EX-ADHPS (HS4)",
        "FG_CN_NACE4":"CN-EX-ROW (NACE4)",
        "FG_CN_dUSetal_NACE4":"CN-EX-US+ (NACE4)",
        "FG_CN_dADHPS_NACE4":"CN-EX-ADHPS (NACE4)",
        "CN_DK_FG_NACE4_share":"$\\mathrm"+ "{" + "ImpPen"+ "}^{CN \\rightarrow DK}$",
        "CN_DK_NACE4_share":"$\\mathrm"+ "{" + "ImpPen"+ "}^{CN \\rightarrow DK}$ (All imports)",
        "CN_USetal_WES_share":"$\\mathrm" +"{" + "CES" + "}^{CN\\rightarrow OC}$",
        "NACE2":"two-digit NACE",
        "NACE3":"three-digit NACE",
        "NACE4":"four-digit NACE",
        "GF_BRANCHE_07":"six-digit NACE",
        "offshoring_allyears":"offshoring",
        "init_log_EMS_ENERGI_CO2_int":"Initial log CO2 intensity",
        "WES_NON_CN":"WES",
        "EMS_ENERGI_CO2_int_meandev":"CO2 int. dev. from firm mean", 
        "offshoring_allyears_meandev":"offshoring dev. from firm mean ", 
        "OMS_meandev":"sales dev. from firm mean", 
        "CN_DK_FG_NACE4_share_meandev":"$\\mathrm"+ "{" + "ImpPen"+ "}^{CN \\rightarrow DK}$ dev. from firm mean",
        "VTV":"value-added",
        "EMS_ENERGI_CO2ubio":"CO2 (no biomass)",
        "EMS_ENERGI_CO2ubio_int":"CO2 int. (no biomass)",
        "EMS_ENERGI_CO2ubio_VTV_int": "CO2 VA. int. (no biomass)",
        "CN_DK_FG_NACE4_share_yeardev":"$\\mathrm"+ "{" + "ImpPen"+ "}^{CN \\rightarrow DK}$ dev. from year mean",
        "OMS_yeardev":"sales dev. from year mean",
        "CN_IP_running_OMS":"$\\mathrm"+ "{" + "ImpPen"+ "}^{CN \\rightarrow DK}$"
    }
    if var.startswith("log_"):
        prefix, var = "log ", var[4:]
    else:
        prefix = ""
    if var in variable_names.keys():
        return prefix + variable_names[var]
    else:
        return prefix + var

def translate_var(var, first_letter_capitalized=True):
    var = variable_names(var).replace("_", " ")
    if first_letter_capitalized:
        if var.startswith("log "):
            var = var[0:4] + var[4].upper() + var[5:]
        else:
            var = var[0].upper() + var[1:]
    return var

def stat_names(stat):
    stat_names = {
        "sum":"total",
        "std":"std. dev.",
        "mean":"mean",
        "activity_share":"act. share",
        "N":"obs."
    }
    if stat in stat_names.keys():
        return stat_names[stat]
    else:
        return stat

def translate_stat(stat, first_letter_capitalized=True):
    stat = stat_names(stat).replace("_", " ")
    if first_letter_capitalized:
        stat = stat[0].upper() + stat[1:]
    return stat

def other_names(other):
    other_names = {
        "bare_minimum":"bare minimum",
        "bare_minimum_single": "BM Single",
        "hjmx":"HJMX",
        "hjmx_o":"HJ-OF",
        "hjmx_o_99f":"HJ-OF-F-99",
        "hjmx_o":"HJ-OF",
        "only_o":"OF",
        "only_o_fuels":"OF-F",
        "only_o_99f":"OF-F99",
        "o_vtv_fuels":"OF-F-VA",
        "o_vtv_99f":"OF-F99-VA",
        "bm_off300_NON_CN":"bm O>300",
        "bm_off500_NON_CN":"bm O>500",
        "bm_off750_NON_CN":"bm O>750",
        "bm_off1000_NON_CN":"bm O>1000",
        "bm_off500_WES50_NON_CN":"bm O>750-WES>50",
    }
    if other in other_names.keys():
        return other_names[other]
    else:
        return other

def translate_other(other, first_letter_capitalized=True):
    other = other_names(other).replace("_", " ")
    if first_letter_capitalized:
        other = other[0].upper() + other[1:]
    return other


def country_regions(country_region):
    cr = country_region.lower()
    assert cr in ["eastern_europe", "usetal", "adhps", "cnhk"], "country region not defined"
    if cr == "eastern_europe":
        lst = Eastern_Europe = ["EE", "LV", "LT", "PL", "CZ", "SK", "HU", "SL", "BG", "RO", "MT", "CY"]
    elif cr == "usetal":
        lst = ["US", "JP", "KR", "AU", "XO", "CA", "MX", "NZ"] ## "GB", "DE"
    elif cr == "adhps":
        lst = ["US", "AU", "FI", "DE", "JP", "NZ", "ES", "CH"]
    elif cr == "cnhk":
        lst = ["CN", "HK"]
    return lst

def country_region_landnums(country_region):
    trade = "I:/workdata/706651/data/trade/"
    country_key = pd.read_sas(trade + "input/land_nogle" + ".sas7bdat", encoding="iso-8859-1")
    country_key["LAND_NUM"] = country_key["LAND_NUM"].astype("int")
    return country_key[country_key.LAND_ALFA.isin(country_regions(country_region))]["LAND_NUM"].tolist()

def parameter_estimates(LHS_var, RHS_var, regtype="single", sample="main"):
    assert LHS_var in ["emsint", "sales"]
    assert RHS_var in ["imppen", "offshoring"]
    assert regtype in ["single", "joint", "hetero_main", "hetero_q34", "hetero_q4"]

    if sample == "main":
        parameter_values = {
            "emsint": {
                "imppen":{
                    "single":-1.3157,
                    "joint":-2.0029,
                    "hetero_main":-1.4052,
                    "hetero_q4":-3.3583
                },
                "offshoring":{
                    "single":-0.5738,
                    "joint":-0.6736,
                    "hetero_main":-0.6352,
                    "hetero_q34":-0.0675
                }
            },
            "sales":{
                "imppen":{
                    "single":-2.0382,
                    "joint":-1.4093,
                    "hetero_main":-0.9926,
                    "hetero_q4":-1.6907
                },
                "offshoring":{
                    "single":0.6867,
                    "joint":0.6165,
                    "hetero_main":0.5996,
                    "hetero_q34":0.1716
                }
            }
        }
    else:
        raise Exception("Accepts only sample 'main'.")
    value = parameter_values[LHS_var][RHS_var][regtype]
    assert value is not np.nan, "Parameter estimate is not retrievable."
    return value

def primary_variables(var):
    if var == "imppen":
        return "CIP_it"
    else:
        raise Exception()