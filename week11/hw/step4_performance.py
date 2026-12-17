"""HW11 Step 4 - Performance Comparison：Python List vs NumPy vs Pandas Series
任務：計算庫存標價總值 sum(Price * Stock)。
計時範圍只含運算本身，不含讀檔與資料結構建立；每種方法 10 次取平均。
"""
import math
import time

import numpy as np
import pandas as pd

SIZES = [1_000, 10_000, 100_000, 1_000_000]
REPEAT = 10

df = pd.read_csv("cleaned_books.csv", encoding="utf-8-sig")
base_price = df["Price"].to_numpy()
base_stock = df["Stock"].to_numpy()


def timeit(func):
    """執行 REPEAT 次，回傳 (平均秒數, 最後一次結果)。"""
    times = []
    for _ in range(REPEAT):
        t0 = time.perf_counter()
        result = func()
        times.append(time.perf_counter() - t0)
    return sum(times) / REPEAT, result


rows = []
for n in SIZES:
    reps = math.ceil(n / len(base_price))                  # 重複清理後資料以擴增至 n 筆
    price_np = np.tile(base_price, reps)[:n]
    stock_np = np.tile(base_stock, reps)[:n]
    price_list, stock_list = price_np.tolist(), stock_np.tolist()   # 資料結構建立 (不計時)
    price_s, stock_s = pd.Series(price_np), pd.Series(stock_np)

    t_list, r_list = timeit(lambda: sum(p * s for p, s in zip(price_list, stock_list)))
    t_np, r_np = timeit(lambda: np.sum(price_np * stock_np))
    t_pd, r_pd = timeit(lambda: (price_s * stock_s).sum())

    assert math.isclose(r_list, r_np, rel_tol=1e-9) and math.isclose(r_list, r_pd, rel_tol=1e-9), \
        f"結果不一致：{r_list} {r_np} {r_pd}"                # 確認三種方法結果一致
    rows.append({"size": n, "result": round(float(r_np), 2),
                 "list_ms": t_list * 1e3, "numpy_ms": t_np * 1e3, "pandas_ms": t_pd * 1e3})
    print(f"n={n:>9,}  總值={r_np:>16,.2f}  List {t_list*1e3:10.3f} ms | "
          f"NumPy {t_np*1e3:8.3f} ms | Pandas {t_pd*1e3:8.3f} ms")

res = pd.DataFrame(rows)
res["numpy_speedup"] = res["list_ms"] / res["numpy_ms"]
res["pandas_speedup"] = res["list_ms"] / res["pandas_ms"]
print("\n", res.round(3).to_string(index=False))
res.to_csv("performance_results.csv", index=False)

try:                                                       # 產生圖表供報告使用
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for col, label in [("list_ms", "Python List"), ("numpy_ms", "NumPy Array"), ("pandas_ms", "Pandas Series")]:
        ax.plot(res["size"], res[col], marker="o", label=label)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("Dataset size"); ax.set_ylabel("Mean time (ms)")
    ax.set_title("Inventory value: execution time (10 runs mean)")
    ax.grid(True, which="both", alpha=0.3); ax.legend()
    fig.tight_layout(); fig.savefig("performance_chart.png", dpi=150)
    print("圖表已儲存：performance_chart.png")
except ImportError:
    pass
