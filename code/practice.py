from pathlib import Path
import pandas as pd
import numpy as np
import datetime

# 🚨 에러의 원인이었던 pandas_datareader 라이브러리는 아예 쓰지 않습니다!

DATASET_DIR = Path(__file__).resolve().parent.parent / "dataset"

def load_exchange_rate(filename, column_name):
    df = pd.read_excel(
        DATASET_DIR / filename,
        sheet_name="데이터",
        usecols=["date", "rate"],
    )
    df["date"] = pd.to_datetime(df["date"], format="%Y/%m")
    return df.rename(columns={"rate": column_name})

def load_import(filename, column_prefix):
    # The import files have metadata in the first two rows and a two-row header.
    df = pd.read_excel(DATASET_DIR / filename, header=[2, 3])
    df = df.loc[:, [("date", "년월"), ("import", "cost"), ("import", "weight")]].copy()
    df.columns = [
        "date",
        f"{column_prefix}_import_cost",
        f"{column_prefix}_import_weight",
    ]
    df["date"] = pd.to_datetime(df["date"].astype(str), format="%Y%m")
    return df

def load_export(filename,column_prefix):
    df = pd.read_excel(DATASET_DIR /filename, header = [2,3])
    df = df.loc[:, [("date", "년월"), ("export", "cost")]].copy()
    df.columns = [
        "date",
        f"{column_prefix}_export_cost"
    ]
    df["date"] = pd.to_datetime(df["date"].astype(str), format="%Y%m")
    return df

# 1. 데이터 로드
df_dollar = load_exchange_rate("won_dollar_rate.xlsx", "won_dollar_rate")
df_yen = load_exchange_rate("won_yen_rate.xlsx", "won_yen_rate")
df_etchinggas = load_import("etchinggas_import.xlsx", "etchinggas")
df_photoresist = load_import("photoresist_import.xlsx", "photoresist")
df_wafer = load_import("wafer_import.xlsx", "wafer")
df_export = load_export("semiconductor_export.xlsx","semiconductor")

# 2. 데이터 병합
df_merged = df_dollar.merge(
    df_yen, on="date", how="outer", validate="one_to_one"
)

for df_import in (df_etchinggas, df_photoresist, df_wafer):
    df_merged = df_merged.merge(
        df_import, on="date", how="outer", validate="one_to_one"
    )
    
df_merged = df_merged.merge(
    df_export, on="date", how="outer", validate="one_to_one"
)

# ==========================================
# 🚀 3. 일본 PPI(생산자물가지수) URL 직접 호출 및 병합
# ==========================================
try:
    # API 패키지 없이 FRED 서버에서 CSV 파일을 직접 판다스로 읽어옵니다.
    ppi_url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=JPNPPDMMINMEI"
    df_ppi = pd.read_csv(ppi_url)
    
    # 컬럼명 정리 및 날짜 포맷팅
    df_ppi.columns = ['date', 'japan_ppi']
    df_ppi['date'] = pd.to_datetime(df_ppi['date'])
    
    # 결측치(.)가 있을 수 있으므로 숫자형으로 강제 변환
    df_ppi['japan_ppi'] = pd.to_numeric(df_ppi['japan_ppi'], errors='coerce')
    
    # 기존 df_merged에 날짜(date)를 기준으로 병합 (Left Join)
    df_merged = df_merged.merge(
        df_ppi, on='date', how='left'
    )
    
    # 결측치를 직전 달 데이터로 채움 (최신 문법 적용)
    df_merged['japan_ppi'] = df_merged['japan_ppi'].ffill()

except Exception as e:
    print(f"FRED 데이터 호출 실패: {e}")

# ==========================================
# 4. 정렬 및 더미 변수 생성 후 엑셀 저장
# ==========================================
df_merged = df_merged.sort_values("date").reset_index(drop=True)

# 19년 7월 ~ 23년 6월 수출 규제 더미
df_merged['export_restriction'] = np.where(
    (df_merged['date'] >= '2019-07-01') & (df_merged['date'] <= '2023-06-30'), 
    1, 
    0
)

# 인덱스 없이 깔끔하게 저장
df_merged.to_excel(DATASET_DIR / "result_data.xlsx", index=False)
print("✅ result_data.xlsx 파일이 성공적으로 생성되었습니다!")
