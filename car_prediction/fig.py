# 印刷用データのフォーマットは以下です：https://www.canva.com/design/DAGpvQ031rw/eCL4wUvTpB6SYBRKjqC8Cw/edit?utm_content=DAGpvQ031rw&utm_campaign=designshare&utm_medium=link2&utm_source=sharebutton
# 予測部分を差し替えて使ってください

import pandas as pd
import calendar
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Macの文字化け対策：Hiraginoフォントを使用
plt.rcParams["font.family"] = "Hiragino Sans"

# === CSV読み込み ===
df = pd.read_csv("2025_june_prediction.csv", encoding="utf-8-sig")
df["date"] = pd.to_datetime(df["date"])
df["day"] = df["date"].dt.day

# === 混雑スコア計算 ===
def calc_score(car):
    if car < 200: return 1
    elif car < 300: return 2
    elif car < 400: return 3
    elif car < 500: return 4
    elif car < 600: return 5
    elif car < 700: return 6
    elif car < 800: return 7
    elif car < 900: return 8
    elif car < 1000: return 9
    else: return 10

df["score"] = df["predicted_car"].apply(calc_score)

# === 色とラベル対応表 ===
score_colors = {
    1: "#b39ddb", 2: "#64b5f6", 3: "#4fc3f7", 4: "#00bcd4",
    5: "#4caf50", 6: "#cddc39", 7: "#ffeb3b", 8: "#ff9800",
    9: "#ef5350", 10: "#d32f2f"
}
score_labels = {
    1: "閑散", 2: "やや空いている", 3: "普通", 4: "やや混雑", 5: "混雑",
    6: "大変混雑", 7: "非常に混雑", 8: "極めて混雑", 9: "危険な混雑", 10: "最大混雑"
}

# === カレンダー構築 ===
month_days = calendar.monthcalendar(2025, 6)
car_map = df.set_index("day")[["predicted_car", "predicted_people", "score"]].to_dict("index")

fig, ax = plt.subplots(figsize=(13, 16))
ax.set_axis_off()

table_data = []
cell_colors = []

for week in month_days:
    row_data = []
    row_colors = []
    for day in week:
        if day == 0:
            row_data.append("")
            row_colors.append("#ffffff")
        else:
            d = car_map.get(day)
            if d:
                # 日付のみ左寄せ風に表示（スペースで調整）
                row_data.append(
                    f"{str(day).ljust(2)}\n"
                    f"{int(d['predicted_car'])}台\n"
                    f"{int(d['predicted_people'])}人\n"
                    f"{score_labels[d['score']]}"
                )
                row_colors.append(score_colors[d["score"]])
            else:
                row_data.append("")
                row_colors.append("#ffffff")
    table_data.append(row_data)
    cell_colors.append(row_colors)

# === 表作成 ===
table = ax.table(
    cellText=table_data,
    cellColours=cell_colors,
    colLabels=["月", "火", "水", "木", "金", "土", "日"],
    cellLoc='center',
    loc='upper left'
)
table.set_fontsize(14)     # 10 → 14 に拡大
table.scale(1.2, 4.5)      # 縦方向をやや拡大

plt.title("白川村混雑度AI予測カレンダー（2025年6月）", fontsize=16)
plt.tight_layout()
plt.show()
