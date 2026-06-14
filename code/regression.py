import pandas as pd
import statsmodels.formula.api as smf

df_model = pd.read_excel(
    '../dataset/result_data_with_logarithm.xlsx',
    sheet_name='Sheet1'
)

if 'date' in df_model.columns:
    df_model['date'] = pd.to_datetime(df_model['date'])
    df_model = df_model.set_index('date')
    
df_model['won_dollar_ma3'] = df_model['won_dollar_rate'].rolling(window=3).mean()

#df_model['weight_usd_fx'] = df_model['photoresist_import_weight'] * df_model['won_dollar_ma3']
df_model['weight_usd_fx'] = df_model['wafer_import_weight'] * df_model['won_dollar_ma3']

df_model['semiconductor_export_cost_lag1'] = df_model['semiconductor_export_cost'].shift(1)
    
df_model = df_model.dropna()

formula = (
   "wafer_import_cost ~ "           # Y: 총 수입 비용 (단위: 천 달러 또는 원)
    "weight_usd_fx + "                     # X1: 기초 조달 비용 (중량 * 달러환율)
    "export_restriction + "                # D: 수출 규제 더미 (고정 비용의 변화)
    "export_restriction:weight_usd_fx + "  # ⭐ D * X1: 규제 이후의 [단가 프리미엄]
    "semiconductor_export_cost_lag1"       # C_t-1: 전월 반도체 호황에 따른 통제
)

model = smf.ols(formula=formula, data=df_model)
results = model.fit(cov_type='HAC', cov_kwds={'maxlags': 3}) 
print(results.summary())
