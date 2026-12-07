from decimal import Decimal, ROUND_HALF_UP

import numpy as np
import pandas as pd
import os
CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aqx_p_488.csv")


def r1(x):
    """四捨五入(half up)至小數點第 1 位，回傳字串"""
    return str(Decimal(str(float(x))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def load_data():
    return pd.read_csv(CSV_FILE, encoding="utf-8-sig")


def main():
    df = load_data()
    df.columns = df.columns.str.strip()
    df["aqi"] = pd.to_numeric(df["aqi"], errors="coerce")
    # 投影片寫 pm2.5_conc，但實際檔案欄位為 pm2.5，兩種都支援
    pm = "pm2.5_conc" if "pm2.5_conc" in df.columns else "pm2.5"
    df[pm] = pd.to_numeric(df[pm], errors="coerce")
    for c in ("county", "sitename"):
        df[c] = df[c].astype(str).str.strip()

    def stats(col):
        v = df[col].dropna().to_numpy(dtype=float)
        name = "AQI" if col == "aqi" else "PM2.5"
        print(f"平均{name}: {r1(np.mean(v))}")
        print(f"最高{name}: {r1(np.max(v))}")
        print(f"最低{name}: {r1(np.min(v))}")
        print(f"{name}標準差: {r1(df[col].std())}")  # pandas 預設樣本標準差 ddof=1

    def county_rank():
        m = df.dropna(subset=["aqi"]).groupby("county")["aqi"].mean()
        m = m.sort_values(ascending=False, kind="stable")
        for county, v in m.items():
            print(f"{county}: {r1(v)}")

    def county_max():
        d = df.dropna(subset=["aqi"])
        idx = d.groupby("county")["aqi"].idxmax()
        for county, i in idx.items():
            row = d.loc[i]
            t = pd.to_datetime(row["datacreationdate"], errors="coerce")
            ts = t.strftime("%Y-%m-%d %H:%M") if pd.notna(t) else str(row["datacreationdate"])
            print(f"{county} {row['sitename']} {r1(row['aqi'])} {ts}")

    while True:
        try:
            line = input("請輸入功能(1-4):")
        except EOFError:
            break
        try:
            n = int(line.strip())
        except ValueError:
            print("Error")
            continue
        if n == 1:
            stats("aqi")
        elif n == 2:
            stats(pm)
        elif n == 3:
            county_rank()
        elif n == 4:
            county_max()
        else:
            print("Error")


if __name__ == "__main__":
    main()