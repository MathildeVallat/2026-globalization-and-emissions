#%%
import pandas as pd
import os

# WORLD
input_path = "I:/Workdata/706651/Projects/TradeAndEmissions/Data/datasets/BACI/BACI.pkl"
output_dir = "I:/Workdata/706651/Projects/TradeAndEmissions/replication_package/output/data/firm_specific_CIP"
output_file = "0.World_ES.dta"
output_path = os.path.join(output_dir, output_file)
df = pd.read_pickle(input_path)
df_not_dk = df[(df['origin'] != 'DK')&(df['destination'] != 'DK')]
df_new = df_not_dk[['AAR', 'hs6','shift']]
df_new['world_ES'] = df_new.groupby(['AAR', 'hs6'])['shift'].transform('sum')
df_new['world_ES'] = df_new['world_ES'].astype(float)
df_new = df_new.drop(columns = 'shift')
FINAL = df_new.drop_duplicates()
os.makedirs(output_dir, exist_ok=True)
FINAL.to_stata(output_path, write_index=False)

# NMS
input_path = "I:/Workdata/706651/Projects/TradeAndEmissions/Data/datasets/BACI/BACI.pkl"
output_dir = "I:/Workdata/706651/Projects/TradeAndEmissions/replication_package/output/data/firm_specific_CIP"
output_file = "1.NMS_WES.dta"
output_path = os.path.join(output_dir, output_file)
df = pd.read_pickle(input_path)
nms = ["EE", "LV", "LT", "PL", "CZ", "SK", "HU", "SL", "BG", "RO", "MT", "CY"]
df_NMS = df[df['origin'].isin(nms)]
os.makedirs(output_dir, exist_ok=True)
df_NMS.to_stata(output_path, write_index=False)

# CHINA

input_path = "I:/Workdata/706651/Projects/TradeAndEmissions/Data/datasets/BACI/BACI.pkl"
output_dir = "I:/Workdata/706651/Projects/TradeAndEmissions/replication_package/output/data/firm_specific_CIP"
output_file = "1.Chinese_WES.dta"
output_path = os.path.join(output_dir, output_file)
df = pd.read_pickle(input_path)
df_china = df[df['origin'] == 'CN']
os.makedirs(output_dir, exist_ok=True)
df_china.to_stata(output_path, write_index=False)

