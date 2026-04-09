#########################
#   PYTHON FUNCTIONS
#########################

"""Loads all packages for working in the projects data_construction and offshoring"""

#Classics
import os
import sys
import re
import collections
import subprocess
import math
import warnings
import shutil
import datetime
import pickle
import copy
from itertools import permutations
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

#Custom ones
sys.path.append(os.getcwd().split("TradeAndEmissions")[0] + "TradeAndEmissions\\pyfuncs")
import python_to_latex as pytex #TexTable, write_tbls_to_latex, write_figs_to_latex
import save_and_load as sal
import datasciencefuncs as dsfuncs
import statbank
import figures
import masterdata
import stata

#from firm
sys.path.append("I:/Workdata/706651/data/firm/code")
import firm_funcs


