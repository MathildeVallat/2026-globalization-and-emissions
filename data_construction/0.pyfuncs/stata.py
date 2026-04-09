#########################
#   PYTHON FUNCTIONS
#########################



""" Defines a set of functions for using stata directly from Python."""

#%% Packages

import subprocess
import os
import shutil
import re
import pandas as pd

#%% Functions

def write_do_file(df, stata_commands, keep_dofile=False):
    """  Runs a regression with user-specified input and returns the results in a dataframe. """
    
    df.to_stata("stata_data.dta", write_index=False)
    with open("stata_temp" + ".do", "w") as f:
        f.write('clear all \nset more off \ncd "' + os.getcwd() + '"')
        f.write('\nuse stata_data')
        f.write('\neststo: ' + stata_commands + '\n')
        f.write('esttab using "stata_output_temp.csv", replace stats(r2) plain \n')
        f.write('exit, STATA clear')
    print(keep_dofile)

def run_do_file(filename, keep_dofile=False):
    """Runs the specified do-file. Stata DO-file is then deleted - does not work right now"""

    filename = filename.replace(".do", "")

    subprocess.call(['C:/Program Files/Stata16/StataMP-64', "/e", "do", filename + ".do"])
    
    if not keep_dofile:
        try:
            os.remove(os.getcwd() + "\\" + filename +".do")
        except OSError:
            print("The file " + filename + " is still active and was not deleted.")


def construct_regtables(filename="REGRESSIONS"):
    """Takes all .tex files in the code folder and assumes that they are tables. Puts those tables together in a collective
    tex-file and runs it. Saves the pdf to the output folder. Makes a few changes to the tables (currently only font size)."""

    if not os.getcwd().split("\\")[-1] == "code":
        raise Exception("Current directory is not a 'code' folder")

    latex_start = latex_preamble()

    files_and_times = [[file, os.path.getmtime(os.getcwd() + "\\" + file)] for file in os.listdir(os.getcwd()) if file.endswith((".tex"))]
    tex_files = pd.DataFrame(files_and_times, columns=["file", "time"]).sort_values(by="time")["file"].to_list()

    send_home_pdf = False
    testing = False
    if testing:
        f = open(filename + ".tex", 'w')
    with open(filename + ".tex", 'w') as f:
        f.write(latex_start)

        if testing:
            file = tex_files[0]
        for file in tex_files:
            send_home_tex = False
            f.write("\n\n\n \\vspace{2cm}\n")
            
            if testing:
                texfile = open(os.getcwd() + "/" + file, "r")
            with open(os.getcwd() + "/" + file, "r") as texfile:
                lines_orig = texfile.readlines()
                lines_final = lines_orig.copy()

                if bool(re.search("label{[a-zA-Z]+:(.+)}}", "\n".join(lines_orig))):
                    label = re.search("label{[a-zA-Z]+:(.+)}}", "\n".join(lines_orig)).group(1)
                    send_home_tex = True
                    send_home_pdf = True

                n = 0
                if testing:
                    i = 0
                    line = lines_orig[i]
                    line_n = lines_final[n]
                for i, line in enumerate(lines_orig):
                    
                    #Make floats use '!htbp' rather than 'htbp'
                    pattern = r"(begin{table}\[)htbp(\])"
                    if bool(re.search(pattern, line)):
                        insert = r"\1!htbp\2"
                        line = re.sub(pattern, insert, line)
                        lines_final[n] = line
                        #Select fontsize aswell after table has been initiated
                        insert = "\\scriptsize\n"
                        lines_final.insert(i + 1, insert)
                        n += 1

                    #if we just passed the caption, start the threeparttable
                    #This positioning is needed for the \captionsetup[table]{width=0.85\textwidth} command
                    pattern = r"\\caption"
                    if bool(re.search(pattern, line)):
                        insert = "\\begin{threeparttable}\n"
                        lines_final.insert(n + 1, insert)
                        n += 1
                    
                    pattern = r"\\bottomrule\n"
                    if bool(re.search(pattern, lines_orig[i])): #i+1 før
                        insert = "\\end{tabular}\n\\begin{tablenotes}[flushleft]\n\\item \\emph{Notes:} "
                        lines_final[n] = line + insert

                    pattern = r"\\multicolumn{[0-9]+}{l}{\\footnotesize (.*)}\\\\\n"
                    if bool(re.search(pattern, line)):
                        lines_final[n] = re.search(pattern, line).group(1) + "\n"

                    pattern = r"\\end{tabular}\n"
                    if bool(re.search(pattern, lines_orig[i])):
                        lines_final[n] = "\\end{tablenotes}\n\\end{threeparttable}\n"
                    #Move n to next line
                    n += 1
            f.writelines(lines_final)
            f.write("\n\n\n \\vspace{2cm}\n")
            
            #File is closed and can therefore be moved
            if send_home_tex:
                with open(os.getcwd() + "/" + label + ".tex", "w") as texfile:
                    texfile.writelines(lines_final)
                shutil.move(os.getcwd() + "/" + label + ".tex", os.getcwd() + "/../output/send_home/" + label + ".tex")
        f.write("\n" + "\\end{document}\n")    
    compile_latex(filename)

    if send_home_pdf:
        print("send_home_pdf")
        shutil.copy(os.getcwd() + "\\" + filename + ".pdf", os.getcwd() + "/../output/send_home/" + filename + ".pdf")

    clean_up(filename)


def latex_preamble():
    """ Set up the latex preamble (packages etc.)"""


    latex_start = "\n" + \
    "\\documentclass{article}\n" + \
    "\\usepackage[utf8]{inputenc}\n" + \
    "\\usepackage[T1]{fontenc}\n" + \
    "\\usepackage{threeparttable}\n" + \
    "\\usepackage{booktabs}\n" + \
    "\\usepackage{geometry}\n" + \
    "\\usepackage{amsmath}\n" + \
    "\\usepackage{floatrow}\n" + \
    "\\floatsetup[table]{capposition=top}\n" + \
    "\\floatsetup[figure]{capposition=top}\n" + \
    "\\usepackage{float}\n" + \
    "\\usepackage{graphicx}\n" + \
    "\\geometry{a4paper, top = 30mm, bottom = 30mm, left = 5mm, right = 5mm}\n" + \
    "\n" + \
    "\\usepackage{caption}\n" + \
    "\\captionsetup[table]{width=0.85\\textwidth}" + \
    "\\captionsetup[figure]{width=0.85\\textwidth}" + \
    "\\usepackage{tocloft}\n" + \
    "\\renewcommand\\cftfigafterpnum{\\vskip7pt\\par}\n" + \
    "\\renewcommand\\cfttabafterpnum{\\vskip7pt\\par}\n" + \
    "\n" + \
    "\\renewcommand{\\arraystretch}{1.5}\n" + \
    "\n" + \
    "\\begin{document}\n\n" + \
    "\\listoftables\n" + \
    "\\thispagestyle{empty}\n" + \
    "\\newpage\n\n\n"
    

    return latex_start


def compile_latex(filename):
    """ Compiles the .tex files to construct the pdfs."""

    #Run twice to make sure references are also updated in Table of contents
    first_run = subprocess.Popen(['pdflatex', filename + ".tex"], shell=False)
    first_run.wait()
    second_run = subprocess.Popen(['pdflatex', filename + ".tex"], shell=False)
    second_run.wait()

def clean_up(filename):
    """Removes unnecessary files from drive + moves pdfs"""
    #Move PDF to output folder
    shutil.move(os.getcwd() + "\\" + filename + ".pdf", os.getcwd() + "\\..\\output\\" + filename + ".pdf")
    
    file_extensions = [".aux", ".log", ".lot", ".pdf", ".lof", ".tex"]
    latex_files = [file for file in os.listdir(os.getcwd()) if file.endswith(tuple(file_extensions))]
    for file in latex_files:
        try:
            os.remove(os.getcwd() + "\\" + file)
        except OSError:
            print("The file" + file + " is still active and was not deleted.")



#%%
