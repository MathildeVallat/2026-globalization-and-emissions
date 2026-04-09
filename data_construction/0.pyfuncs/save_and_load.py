#########################
#   PYTHON FUNCTIONS
#########################

""" This defines a set of functions used for e.g. 
savings files following the input-code-output structure
"""

import os
import re
import win32com.client
import pandas as pd
import pickle

# %% This defines the save function
def save(df, filename, folder=None, sheet_names=None, labels=False):
    """ This function saves the dataframe df in the relevant output folder 
    under the name provided with the 'filename' argument. 
    It also creates a corresponding shortcut in the input folder of the next step of the project,
    i.e. if the current folder is named '1_' it will save shortcuts to '2_' if this is unique.
    If not unique, it will fail and ask for the third argument, 'folder' instead. This argument can either be 'all' or
    the name of a specific folder. If folder is set to False, will not save any shortcuts.
    """

    #Check if current user is in a folder called code
    if os.getcwd().split('\\')[-1] != "code":
        raise Exception('Current folder is not named code. Instead is is named {}'.format(os.getcwd().split("\\")[-1]))

    # step = os.getcwd().split('\\')[-2][0]
    file_type = "." + filename.split(".")[-1]

    save_path = "../" + define_save_folder(folder=folder) + "/" + filename
    if isinstance(df, pd.DataFrame):
        #Check filetype and save to disk
        if file_type == ".xlsx":
            df.to_excel(save_path, index=False)
        elif file_type == ".csv":
            df.to_csv(save_path, index=False)
        elif file_type == ".dta":
            if labels is not False:
                df.to_stata(save_path, variable_labels=labels)
            else:
                df.to_stata(save_path)
        elif file_type == ".pkl":
            df.to_pickle(save_path)
        else:
            raise Exception("Filetype not compatible. The filetype was {}".format(file_type))
    elif isinstance(df, list):
        list_of_dfs = df
        for ele in list_of_dfs:
            if not isinstance(ele, pd.DataFrame):
                raise Exception("List provided includes non-dataframe elements.")
        if isinstance(sheet_names, list):
            assert len(list_of_dfs) == len(sheet_names), "Number of dfs and number of sheet names are not the same"
        else:
            sheet_names = ["Sheet" + str(i) for i in range(1, len(list_of_dfs) + 1)]
        
        if file_type == ".xlsx":
            with pd.ExcelWriter(save_path) as writer:
                for i, df in enumerate(list_of_dfs):
                    df.to_excel(writer, sheet_names[i], index=False)
                writer.save()
        else:
            raise Exception("When writing multiple dataframes, it must be for an xlsx-file (multiple sheets).")

def define_save_folder(folder=None):
    if "TradeAndEmissions\\Offshoring" in os.getcwd():
        if folder is None:
            folder = "output"
        else:
            assert folder in ["output", "summary_stats", "intermediate_data"], "Folder argument must be 'output', 'summary_stats' or 'intermediate_data'"
    elif "TradeAndEmissions\\data_construction" in os.getcwd():
        if folder is None:
            folder = "summary_stats"
        else:
            assert folder in ["summary_stats", "intermediate_data"], "Folder argument must be 'summary_stats' or 'intermediate_data'"
    return folder
    
def save_df_for_moduletesting(df, name):
    df.to_pickle(os.getcwd().split("TradeAndEmissions")[0] + "TradeAndEmissions/pyfuncs/module_testing/input/" + name.replace(".pkl", "") + ".pkl")

def save_final_dataset(obj, filename=None):
    
    if len(filename.split(".")) == 1:
        filename = filename + ".pkl"
    
    file_type = "." + filename.split(".")[-1]
    if file_type != ".pkl":
        raise Exception("only saves as pickles at the moment")
    folder = os.getcwd().split("data_construction\\")[1].split("\\")[0]
    if isinstance(obj, pd.DataFrame):
        obj.to_pickle("I:/Workdata/706651/Projects/TradeAndEmissions/Data/datasets/" + folder + "/" + filename)   
    elif isinstance(obj, dict) or isinstance(obj, list):
        with open("I:/Workdata/706651/Projects/TradeAndEmissions/Data/datasets/" + folder + "/" + filename, "wb") as handle:
            pickle.dump(obj, handle)
    else:
        raise Exception("Only handles dataframes, dicts and lists at the moment")

def load_basic_dataset(name):
    return pd.read_pickle("I:/Workdata/706651/Projects/TradeAndEmissions/Data/datasets/" + name.replace(".pkl", "") + ".pkl")

def load_sample(name):
    return pd.read_pickle(os.getcwd().split("TradeAndEmissions")[0] + "TradeAndEmissions\\Offshoring\\Sample_selection\\output\\" + name.replace(".pkl", "") + ".pkl")
    


def initialize_STATS():
    """ Creates empty dataframe with appropriate column names"""
    return pd.DataFrame(columns=["Description", "Value", "Used in thesis text as"])

def add_row_to_STATS(STATS, list_of_vals):
    """Adds a row to the STATS object at the appropriate position. """
    assert isinstance(list_of_vals, list) and len(list_of_vals) >= 2 and len(list_of_vals) <= 3, "List of vals are not compatible"

    if len(STATS.index) == 0:
        index = 0
    elif list_of_vals[0] in list(STATS["Description"]):
        print("Value will be overwritten as its description was already in STATS.")
        index = STATS[STATS.loc[:, "Description"] == list_of_vals[0]].index
    else:
        index = STATS.index.max() + 1

    if len(list_of_vals) == 2:
        list_of_vals.append("-")

    STATS.loc[index, :] = list_of_vals
    return STATS