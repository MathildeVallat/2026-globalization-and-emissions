# Replication Package: The Impact of Offshoring and Import Competition on Carbon Emissions

This repository contains the replication code and workflow for reproducing the empirical analysis in *“The Impact of Offshoring and Import Competition on Carbon Emissions”* by Jonathan Leisner, Jakob R. Munch, August Twile Nielsen, and Georg Schaur. I contributed to this project as a Research Assistant.

## Overview

The project reconstructs firm-level measures of offshoring, import competition, and carbon emissions using detailed administrative microdata from Denmark, combined with international trade and environmental datasets. The full pipeline integrates data construction, variable generation, and production of all tables and figures presented in the paper.

The codebase is written in Python and Stata, and is structured to run sequentially from raw data processing to final outputs. A full replication run takes approximately 6 hours, with the majority of time spent on dataset construction.

## Data Access

The primary data sources consist of confidential Danish administrative registers hosted by Statistics Denmark. Due to strict data protection regulations:

- Data cannot be downloaded or accessed locally  
- Access is restricted to approved researchers via secure remote servers  
- Replication requires affiliation with an approved research institution and project authorization  

Additional publicly available datasets used include:

- BACI (CEPII) bilateral trade data  
- UN Comtrade trade statistics  
- Exiobase MRIO tables for emissions  
- EU ETS registry data  

## Repository Structure

The repository is organized into three main components:

### `data_construction/`

Core data pipeline for building the analysis dataset.

- `0.pyfuncs/` – Shared Python helper functions  
- `1.main_datasets/` – Constructs and merges core datasets (main pipeline; ~5 hours runtime)  
- `2.firm_specific_CIP/` – Computes firm-level import penetration and exposure measures (Stata)  
- `3.leakage_rates/` – Calculates carbon leakage rates (Stata)  

### `tables/`

Scripts to reproduce all tables in the paper:

- Main regression tables  
- Appendix tables  
- Counterfactual decomposition results  

### `figures/`

Scripts to reproduce all figures:

- Scatterplots (Stata)  
- Selected figures in Python and R  

## Replication Workflow

To fully reproduce the results:

1. **Run data construction pipeline**
   - Execute all scripts in:
     - `1.main_datasets/`
     - `2.firm_specific_CIP/`
     - `3.leakage_rates/`

2. **Generate outputs**
   - Run scripts in `tables/` and `figures/` (order is flexible)

## Key Features

- Construction of firm-level offshoring measures using matched trade data  
- Estimation of import penetration indices (China and other regions)  
- Integration of energy usage and emissions data  
- Use of Bartik-style instruments for causal identification  
- Computation of carbon leakage rates at the firm level  

## Software Requirements

- Python  
- Stata  

Both are preconfigured on Statistics Denmark’s servers.

## Notes

- Due to restricted data access, this repository focuses on code transparency and reproducibility of methodology, rather than full data replication outside secure environments.  
- Detailed comments within scripts provide guidance on inputs, outputs, and processing steps.  
