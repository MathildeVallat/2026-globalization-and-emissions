#########################
#   PYTHON FUNCTIONS
#########################

"""
Defines function that creates a balanced panel
You manually select a dataframe, column that has to be positive in all years, and a start and end year
"""

# %%
import os
import pandas as pd
import re

# %%
def create(df, pol, start, end, id = "JURNR"):
    if pol not in df.columns:
        raise Exception("Selected column is not in column list.")
    if "JURNR" not in df.columns:
        raise Exception("JURNR identifier is not in column list.")
    if "AAR" not in df.columns:
        raise Exception("AAR is not in column list.")
    PANEL = df[(df[pol] > 0) & (df.AAR.isin(list(range(start, end +1))))]
    v = PANEL.JURNR.value_counts()
    PANEL = PANEL[PANEL.JURNR.isin(v.index[v.gt(len(range(start, end +1))-1)])]
    return PANEL
#%%
