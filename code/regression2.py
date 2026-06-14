import pandas as pd
import statsmodels.formula.api as smf

# 1. 파일 불러오기 (원본 데이터 기준)
df_model = pd.read_excel('../dataset/result_data_with_logarithm.xlsx', sheet_name='Sheet1')

if 'date' in df_model.columns:
    df_model['date'] = pd.to_datetime(df_model['date'])
    df_model = df_model.set_index('date')

# ==========================================
# 🚀 2. 핵심: '과거' 3개월 수입 중량 이동평균 만들기
# ==========================================
# shift(1)을 먼저 해서 당월 데이터를 뺀 다음, rolling(3)으로 과거 3개월의 평균을 구합니다.
df_model['weight_ma3_lag1'] = df_model['wafer_import_weight'].shift(1).rolling(window=3).mean()

# 통제 변수 생성: 전월 반도체 수출액
df_model['semiconductor_export_cost_lag1'] = df_model['semiconductor_export_cost'].shift(1)

# 결측치 제거 (shift와 rolling으로 인해 앞의 4개월 정도가 삭제됩니다)
df_model = df_model.dropna()

# ==========================================
# 🚀 3. 제안하신 '자기회귀(Auto-Regressive) 물량 모형'
# ==========================================
formula = (
    "wafer_import_weight ~ "           # Y: 당월 수입 중량
    "weight_ma3_lag1 + "                     # 과거 3개월 수입 중량 평균 (관성)
    "won_dollar_rate + "                     # X: 당월 원/달러 환율
    "export_restriction + "                  # D: 규제 더미
    "export_restriction:won_dollar_rate + "  # D*X: 규제와 환율 교차항
    "semiconductor_export_cost_lag1"         # C: 전월 반도체 수출액
)

# 4. 모델 적합 및 출력
model = smf.ols(formula=formula, data=df_model)
results = model.fit(cov_type='HAC', cov_kwds={'maxlags': 3}) 
print(results.summary())
