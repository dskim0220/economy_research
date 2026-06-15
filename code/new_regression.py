import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

# 1. 전처리가 완료된 데이터 불러오기
df_model = pd.read_excel('../dataset/result_data_with_logarithm.xlsx')

# 2. 파생 변수 생성
# ① 전월 반도체 수출액 (Lag 1개월)
df_model['semiconductor_export_cost_lag1'] = df_model['semiconductor_export_cost'].shift(1)

# ② 종속변수(Y): 원화 환산 1톤당 단가 계산 (비용 / 중량 * 환율)
df_model['etchinggas_unit_price_krw'] = (df_model['etchinggas_import_cost'] / df_model['etchinggas_import_weight']) * df_model['won_dollar_rate']

# 결측치 제거 (shift로 인해 첫 달 데이터에 빈칸이 생기므로)
df_model = df_model.dropna()

# ==========================================
# 3. 로그 선형 모형 (Log-linear Model) 수식
# ==========================================
formula_log = (
    "np.log(etchinggas_unit_price_krw) ~ "       # Y: 원화 환산 1톤당 단가 (로그)
    "np.log(japan_ppi) + "                        # X1: 일본 생산자물가지수 (로그)
    "np.log(won_dollar_rate) + "                  # X2: 원/달러 환율 (로그)
    "np.log(semiconductor_export_cost_lag1) + "   # C: 전월 반도체 수출액 (로그)
    "export_restriction"                          # D: 규제 더미 (로그 안 씌움!)
)

# 4. OLS 회귀분석 적합 (HAC 강건한 표준오차 적용)
model_log = smf.ols(formula=formula_log, data=df_model)
results_log = model_log.fit(cov_type='HAC', cov_kwds={'maxlags': 3})

# 결과 출력
print("="*80)
print("🌟 로그 선형 모형 (Log-linear Model) 회귀분석 결과 🌟")
print("="*80)
print(results_log.summary())