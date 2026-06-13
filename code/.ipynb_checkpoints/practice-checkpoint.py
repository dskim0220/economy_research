import pandas as pd

df_dollar = pd.read_excel('won_dollar_rate.xlsx')
df_yen = pd.read_excel('won_yen_rate.xlsx')
df_wf = pd.read_excel('wafer_import.xlsx')
df_pr = pd.read_excel('photoresist_import.xlsx')
df_hf = pd.read_excel('etchinggas_import.xlsx')

df_dollar['date'] = pd.to_datetime(df_dollar['date'])
df_yen['date'] = pd.to_datetime(df_yen['date'])
df_wf['date'] = pd.to_datetime(df_wf['date'])
df_pr['date'] = pd.to_datetime(df_pr['date'])
df_hf['date'] = pd.to_datetime(df_hf['date'])

df_merged = pd.merge(df_dollar, df_yen, on='date', how='outer')
df_merged = pd.merge(df_merged, df_wf, on='date', how='outer')
df_merged = pd.merge(df_merged, df_pr, on='date', how='outer')
df_merged = pd.merge(df_merged, df_hf, on='date', how='outer')

df_merged = df_merged.sort_values('date').reset_index(drop=True)

df_merged.head()
                                 


