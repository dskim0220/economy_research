from pathlib import Path

import pandas as pd
import numpy as np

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

df_dollar = load_exchange_rate("won_dollar_rate.xlsx", "won_dollar_rate")
df_yen = load_exchange_rate("won_yen_rate.xlsx", "won_yen_rate")
df_etchinggas = load_import("etchinggas_import.xlsx", "etchinggas")
df_photoresist = load_import("photoresist_import.xlsx", "photoresist")
df_wafer = load_import("wafer_import.xlsx", "wafer")
df_export = load_export("semiconductor_export.xlsx","semiconductor")

df_merged = df_dollar.merge(
    df_yen,
    on="date",
    how="outer",
    validate="one_to_one",
)

for df_import in (df_etchinggas, df_photoresist, df_wafer):
    df_merged = df_merged.merge(
        df_import,
        on="date",
        how="outer",
        validate="one_to_one",
    )
    
df_merged = df_merged.merge(
    df_export,
    on="date",
    how="outer",
    validate="one_to_one",
)

df_merged = df_merged.sort_values("date").reset_index(drop=True)

df_merged['export_restriction'] = np.where((df_merged['date'] >= '2019-07-01')&(df_merged['date'] <= '2023-06-30'),1,0)


#DATASET_DIR = Path(__file__).resolve().parent.parent/"dataset"


df_merged.to_excel(DATASET_DIR / "result_data.xlsx")
