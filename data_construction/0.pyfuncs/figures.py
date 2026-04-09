#########################
#   PYTHON FUNCTIONS
#########################

# %%Packages:
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import matplotlib.dates as mdates
from matplotlib import rc
import string #for alphabet
from cycler import cycler

#Legends are not opaque 
plt.rcParams.update({
    "legend.framealpha":1,
    "text.usetex":True,
    "text.latex.preview":True, 
    "font.family":"serif",
    "font.serif":  ['Computer Modern Roman',
                    'DejaVu Sans', 
                    'Bitstream Vera Sans',
                    'Lucida Grande',
                    'Verdana',
                    'Geneva',
                    'Lucid',
                    'Arial',
                    'Helvetica',
                    'Avant Garde',
                    'sans-serif']
})


#%% Functions

def colors():
    colors = "#1f77b4 #ff770e #2ca02c #d62728 #9467bd #8c564b #e377c2 #7f7f7f #bcbd22 #17becf".split()
    plt.rcParams.update({"axes.prop_cycle":cycler(color=colors)})

    return colors

def initialize(n_subplots=1, form='long', additional_wspace=0, additional_figsize=0, additional_height=0):
    """ Initialize figure with size based on number of subplots """
    
    if form == 'long':
        grid_width = 1
        grid_height = n_subplots
        wspace = 0
        scaler = 1
    elif form == 'grid':
        if n_subplots == 1:
            grid_width = 1
        elif n_subplots > 1:
            grid_width = 2
        grid_height = np.ceil(n_subplots/2)
        wspace = 0.25 + additional_wspace
        scaler = 0.65
    else: 
        raise ValueError("Argument 'form' must be either 'long' or 'grid'.")
    
    fig = plt.figure(figsize=(5 + additional_figsize, (3.5 + additional_height)*grid_height*scaler))

    for i in range(1, n_subplots+1):
        fig.add_subplot(grid_height, grid_width, i)

    #Adjust sizes and spacing between subplots
    fig.subplots_adjust(wspace=wspace, hspace=0.3, left=0.15, right=0.85, top=0.95, bottom=0.05)

    return fig

def get_axes(fig, subplot_index=0, secondary_y=False):
    """Retrieve the axes object(s) in figure at index 'subplot_index'."""
    ax = fig.get_axes()[subplot_index]

    if secondary_y:
        ax_right = ax.twinx()
        axes = (ax, ax_right)
    else:
        axes = (ax)

    return axes

def add_legend(ax, ax_right=None, form='long', coords=None, legend_title=None, scaler=None):
    """ Add a legend to the subplot. """
    if scaler is None:
        if form == "long":
            scaler = 1
        elif form == "grid":
            scaler = 0.75
        else:
            raise Exception("Argument 'form' must be either 'long' or 'grid'.")

    lines, labels = ax.get_legend_handles_labels()
    if ax_right is not None:
        lines = lines + ax_right.get_legend_handles_labels()[0]
        labels = labels + ax_right.get_legend_handles_labels()[1]

    if isinstance(coords, tuple):
        ax.legend(lines, labels, fontsize=14.4*scaler, title=legend_title, loc="lower left", bbox_to_anchor=coords, bbox_transform=ax.transAxes)
    else:
        ax.legend(lines, labels, fontsize=14.4*scaler, title=legend_title)

def human_format(num, pos):
    """Changes the units of the given number by removing sets of '000' and adding 'K', 'M' etc. """
    magnitude = 0
    while abs(num) >= 1000:
        magnitude += 1
        num /= 1000.0
    return '%.2f%s' % (num, ['', 'K', 'M', 'B'][magnitude])


def standard_format(ax, translate=None, form="long", subplot_index=None, ax_right=None, x_ticks=None, y_unit_round=2):
    """ Applies standard formatting to fig, translates names based on dict """
    
    if form == "long":
        scaler = 1.1
    elif form == "grid":
        scaler = 0.8
    else:
        raise Exception("Argument 'form' must be either 'long' or 'grid'.")
    
    if subplot_index is None:
        panel = ""
    else:
        panel = "Panel " + string.ascii_uppercase[subplot_index] + ": "

    if translate is not None:
        if "title" in translate:
            ax.set_title(panel + translate["title"], fontsize=18*scaler, pad=10)
    
    if translate is not None:
        if "xlabel" in translate:
            ax.set_xlabel(translate["xlabel"], fontsize=9*scaler)


    #Choose the years as x-axis
    
    if x_ticks == "Yearly":
        if form == "long":
            year_gap = 0
        elif form == "grid":
            year_gap = 1
        ax.xaxis.set_major_locator(ticker.IndexLocator(base=1 + year_gap, offset=0))
    elif x_ticks is not None:
        ax.set_xticks(x_ticks)

    if isinstance(translate, dict):
        if "ylabel" in translate:
            ax.set_ylabel(translate["ylabel"], labelpad=10, fontsize=9*scaler, rotation=90)
    
    #Ticks and their labels
    ax.tick_params(axis="x", which="major", labelsize=8*scaler, labelrotation=0)
    ax.tick_params(axis="y", which="major", labelsize=8*scaler, labelrotation=0)
    
    #Units on y-axis
    if pd.Series(ax.get_yticks()).apply(lambda x: isinstance(x, float)).all() and pd.Series(ax.get_yticks()).apply(lambda x: x.is_integer()).all():
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: format(int(x), ",")))
    else:
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: format(round(x, y_unit_round), ",")))

    #Similar things for the secondary axis
    if ax_right is not None:
        ax_right.set_ylabel(translate["ylabel_secondary"], labelpad=10, fontsize=16*scaler, rotation=90)
        ax_right.tick_params(axis="y", which="major", labelsize=15*scaler, labelrotation=0)
        #units
        if pd.Series(ax_right.get_yticks()).apply(lambda x: isinstance(x, float)).all() and pd.Series(ax_right.get_yticks()).apply(lambda x: x.is_integer()).all():
            ax_right.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: format(int(x), ",")))
        else:
            ax_right.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: format(x, ",")))
    
    ax.set_axisbelow(True) #Makes grey linear appear underneath other graphical elements
    ax.yaxis.grid(color="lightgrey")


