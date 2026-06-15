import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

df_merged = pd.read_excel('../dataset/result_data.xlsx',sheet_name='Sheet1')
df_merged['date'] = pd.to_datetime(df_merged['date'])
df_merged = df_merged.set_index('date')

cols_to_log = [
    'won_dollar_rate', 'won_yen_rate',
    'etchinggas_import_cost', 'etchinggas_import_weight',
    'photoresist_import_cost', 'photoresist_import_weight',
    'wafer_import_cost', 'wafer_import_weight', 'semiconductor_export_cost','japan_ppi'
]

for col in cols_to_log:
    df_merged[f'ln_{col}'] = np.log(df_merged[col])
    
df_merged['ln_won_dollar_rate_lag1'] = df_merged['ln_won_dollar_rate'].shift(1)
#df_merged['ln_won_yen_rate_lag1'] = df_merged['ln_won_yen_rate'].shift(1)
df_merged['ln_won_dollar_rate2'] = df_merged['ln_won_dollar_rate'].shift(2)
df_merged['ln_won_dollar_rate3'] = df_merged['ln_won_dollar_rate'].shift(3)
df_merged['ln_semiconductor_export_rate'] = df_merged['ln_semiconductor_export_cost'].shift(1)

output_path = '../dataset/result_data_with_logarithm.xlsx'
df_merged.to_excel(output_path)

    


