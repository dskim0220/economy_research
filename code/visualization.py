import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

# 1. 폰트 설정 및 마이너스 깨짐 방지
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 2. 데이터 불러오기
df = pd.read_excel('../dataset/result_data_with_logarithm.xlsx')
df['date'] = pd.to_datetime(df['date'])

# 🚀 핵심 교정 1: '총수입액'이 아닌 '원화 환산 1kg당 수입 단가' 계산
# (단위 동기화를 위해 수입액에 1000을 곱한 뒤 중량으로 나누고 환율 적용)
df['wafer_unit_price_krw'] = (df['wafer_import_cost'] * 1000 / df['wafer_import_weight']) * df['won_dollar_rate']

# 🚀 핵심 교정 2: 금액이 너무 커서 Y축이 지저분해지는 것을 막기 위해 '만 원' 단위로 변환
df['wafer_unit_price_manwon'] = df['wafer_unit_price_krw'] / 10000

# 3. 그래프 뼈대 생성
fig, ax1 = plt.subplots(figsize=(12, 6))

# ---------------------------------------------------
# [왼쪽 Y축] 원/달러 환율
# ---------------------------------------------------
color1 = '#1f77b4'
ax1.set_xlabel('연월 (Date)', fontsize=12)
ax1.set_ylabel('원/달러 환율', color=color1, fontsize=12)
ax1.plot(df['date'], df['won_dollar_rate'], color=color1, linewidth=2, label='원/달러 환율')
ax1.tick_params(axis='y', labelcolor=color1)

# ---------------------------------------------------
# [오른쪽 Y축] 포토레지스트 1kg당 수입 단가 (만 원)
# ---------------------------------------------------
ax2 = ax1.twinx()
color2 = '#d62728'
ax2.set_ylabel('웨이퍼 수입 단가 (단위: 만 원 / kg)', color=color2, fontsize=12)
ax2.plot(df['date'], df['wafer_unit_price_manwon'], color=color2, linewidth=2, linestyle='--', label='수입 단가')
ax2.tick_params(axis='y', labelcolor=color2)

# 🚀 핵심 교정 3: Matplotlib 자동 축약 기능(1e4 등) 강제 종료
ax2.ticklabel_format(style='plain', axis='y')

# ---------------------------------------------------
# 수출 규제 기간 음영
# ---------------------------------------------------
plt.axvspan('2019-07-01', '2023-06-30', color='gray', alpha=0.2, label='일본 수출 규제 기간')

# 4. 타이틀 및 레이아웃 정리
plt.title('원/달러 환율 및 웨이퍼 수입 단가 추이', fontsize=16, fontweight='bold', pad=15)
fig.tight_layout()
plt.grid(True, axis='x', linestyle=':', alpha=0.6)

# 범례(Legend) 합치기
import matplotlib.patches as mpatches
lines_1, labels_1 = ax1.get_legend_handles_labels()
lines_2, labels_2 = ax2.get_legend_handles_labels()
patch = mpatches.Patch(color='gray', alpha=0.2, label='일본 수출 규제 기간')

ax1.legend(lines_1 + lines_2 + [patch], labels_1 + labels_2 + ['일본 수출 규제 기간'], loc='upper left')

# 고화질 이미지 저장 및 출력
plt.savefig('exchange_rate_unit_price_plot.png', dpi=300)
plt.show()