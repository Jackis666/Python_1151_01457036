import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

DATA_FILE = Path(__file__).with_name("縣市人口按性別及五齡組.xlsx")
OUTPUT = Path(__file__).with_name("lab11_result.png")
YEARS = range(103, 114)
PYRAMID_YEAR = 113

AGE_LABELS = [f"{a}-{a + 4}" for a in range(0, 100, 5)] + ["100+"]

# Windows / macOS / Linux 的中文字型
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "PingFang TC", "Heiti TC",
                                   "Arial Unicode MS", "Noto Sans CJK TC",
                                   "Noto Sans CJK JP"]
plt.rcParams["axes.unicode_minus"] = False


def clean_name(value):
    """去掉空白，並統一縣市名稱寫法"""
    name = re.sub(r"\s+", "", str(value)).replace("台", "臺")
    return "桃園市" if name == "桃園縣" else name


def to_int(value):
    """把儲存格轉成整數，空白或 '-' 視為 0"""
    if pd.isna(value) or str(value).strip() in ("", "-"):
        return 0
    return int(float(str(value).replace(",", "")))


def age_groups(row):
    """
    欄位順序：0 區域別、1 性別、2 總計、3 零歲、4 1~4歲小計、5~8 各單歲、
    9 之後為 5~9、10~14 ... 95~99、100以上 (共 20 欄)
    回傳 21 個五齡組人口數
    """
    groups = [to_int(row[3]) + to_int(row[4])]          # 0~4 歲
    groups += [to_int(row[i]) for i in range(9, 29)]    # 5~9 歲到 100 歲以上
    if sum(groups) != to_int(row[2]):
        raise ValueError(f"各年齡組加總與總計不符，請檢查欄位格式：{list(row[:12])}")
    return groups


def read_year(book, year):
    """讀取某一年的工作表，回傳 {縣市: {'男': [...], '女': [...]}}"""
    sheet = next((s for s in book.sheet_names
                  if re.sub(r"\D", "", s) == str(year)), None)
    if sheet is None:
        raise ValueError(f"找不到 {year} 年的工作表，現有：{book.sheet_names}")
    df = book.parse(sheet, header=None)

    result = {}
    for i in range(len(df) - 1):
        if clean_name(df.iat[i, 1]) != "男":
            continue
        name = clean_name(df.iat[i, 0])     # 區域名稱寫在「男」那一列
        if name != "總計" and (not name.endswith(("市", "縣")) or len(name) != 3):
            continue
        if clean_name(df.iat[i + 1, 1]) != "女":
            raise ValueError(f"{year} 年 {name}：找不到女性資料列")
        result[name] = {"男": age_groups(df.iloc[i]),
                        "女": age_groups(df.iloc[i + 1])}

    if len(result) != 23:                   # 總計 + 22 縣市
        raise ValueError(f"{year} 年應有 23 筆區域資料，實際讀到 {len(result)}：{list(result)}")
    return result


def aging_index(region):
    """老化指數 = 65歲以上人口 / 0~14歲人口 x 100"""
    total = [m + f for m, f in zip(region["男"], region["女"])]
    young = sum(total[:3])      # 0~4、5~9、10~14
    old = sum(total[13:])       # 65 歲以上
    return old / young * 100


def draw_pyramid(ax, region):
    male, female = region["男"], region["女"]
    y = range(len(AGE_LABELS))
    ax.barh(y, [-v for v in male], color="#4682B4", alpha=0.85, label="男性")
    ax.barh(y, female, color="#FA8072", alpha=0.85, label="女性")
    ax.axvline(0, color="black", linewidth=1)

    limit = max(male + female) * 1.1
    ax.set_xlim(-limit, limit)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{abs(v):,.0f}"))
    ax.set_yticks(y, AGE_LABELS)
    ax.set_xlabel("人口數")
    ax.set_ylabel("年齡層 (歲)")
    ax.set_title(f"台灣人口金字塔 ({PYRAMID_YEAR}年)")
    ax.legend()


def draw_trend(ax, data):
    table = pd.DataFrame({year: {name: aging_index(r) for name, r in data[year].items()}
                          for year in YEARS}).T
    table = table[list(data[PYRAMID_YEAR])]     # 欄位順序同原始資料

    markers = ["o", "s", "^", "D", "v"]
    colors = plt.get_cmap("tab20").colors
    for i, name in enumerate(table.columns):
        ax.plot(table.index, table[name], label=name, linewidth=1.5, markersize=4,
                marker=markers[i % len(markers)],
                color="black" if name == "總計" else colors[(i - 1) % len(colors)])

    ax.set_xticks(list(YEARS), [f"{y}年" for y in YEARS])
    ax.set_xlabel("年份")
    ax.set_ylabel("老化指數")
    ax.set_title(f"各縣市老化指數趨勢 ({YEARS[0]}-{YEARS[-1]}年)")
    ax.grid(alpha=0.3)
    ax.legend(ncol=2, fontsize=8, loc="upper left")
    ax.text(0.98, 0.02, "老化指數 = (65歲以上 / 0-14歲) × 100",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="lightyellow"))
    return table


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA_FILE
    if not path.exists():
        sys.exit(f"找不到資料檔：{path}")

    with pd.ExcelFile(path) as book:
        data = {year: read_year(book, year) for year in YEARS}

    fig, (left, right) = plt.subplots(1, 2, figsize=(18, 9))
    fig.suptitle("台灣人口結構與老化趨勢分析", fontsize=18, fontweight="bold")
    draw_pyramid(left, data[PYRAMID_YEAR]["總計"])
    table = draw_trend(right, data)
    fig.tight_layout()
    fig.savefig(OUTPUT, dpi=150)

    print(f"\n各縣市老化指數 ({YEARS[0]}~{YEARS[-1]}年)")
    print(table.T.round(2).to_string())
    print(f"\n圖片已存成 {OUTPUT}")
    plt.show()


if __name__ == "__main__":
    main()