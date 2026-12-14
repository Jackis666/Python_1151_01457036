import matplotlib.pyplot as plt
import pandas as pd
import yfinance as yf

TICKER = "NVDA"     # 可改成其他股票，例如 "AAPL"、"2330.TW" (台積電)

# 下載股票資料 (日期照投影片範例；yfinance 的 end 不包含當天)
df = yf.download(TICKER, start="2025-01-01", end="2025-12-01", auto_adjust=True)

if df.empty:
    raise SystemExit("沒有下載到資料，請檢查網路或股票代碼。")

# 新版 yfinance 的欄位是兩層 (欄位名稱, 股票代碼)，只保留第一層
if isinstance(df.columns, pd.MultiIndex):
    df.columns = df.columns.get_level_values(0)

# 兩個子圖，共用 X 軸
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 7), sharex=True,
                               gridspec_kw={"height_ratios": [3, 1]})

x = range(len(df))      # 用交易日編號當 X 軸，避免假日造成空隙

# 子圖 1：收盤價折線圖
ax1.plot(x, df["Close"], color="blue", linewidth=1.2, label="Close Price")
ax1.set_title(f"{TICKER} Price and Volume", fontweight="bold")
ax1.set_ylabel("Price")
ax1.legend(loc="upper left")
ax1.grid(alpha=0.3)

# 子圖 2：成交量長條圖
ax2.bar(x, df["Volume"], color="steelblue", alpha=0.6)
ax2.set_xlabel("Date")
ax2.set_ylabel("Volume")
ax2.grid(alpha=0.3)

# 每 22 個交易日 (約一個月) 標一個日期
ticks = list(x)[::22]
ax2.set_xticks(ticks, df.index[ticks].strftime("%Y-%m-%d"), rotation=45, ha="right")

plt.tight_layout()
plt.show()