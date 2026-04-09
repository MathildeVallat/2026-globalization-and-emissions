#%%
import pandas as pd
import os

input_path = "I:/Workdata/706651/Projects/TradeAndEmissions/Data/datasets/Exiobase/exio_region_hs6_emsint_allyears.pkl"
output_dir = "I:/Workdata/706651/Projects/TradeAndEmissions/replication_package/output/data"
output_file = "emsint_pt.dta"
output_path = os.path.join(output_dir, output_file)

df = pd.read_pickle(input_path)

df["M_total"] = pd.to_numeric(df["M_total"], errors="coerce")
df = df.drop(columns=["M_total_mean","S_total_mean", "S_total"])
df_cn = df[df["exio_region"]== "CN"] 
os.makedirs(output_dir, exist_ok=True)
df_cn.to_stata(output_path, write_index=False)

