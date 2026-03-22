# 印刷用データのフォーマットは以下です：https://www.canva.com/design/DAGpvQ031rw/eCL4wUvTpB6SYBRKjqC8Cw/edit?utm_content=DAGpvQ031rw&utm_campaign=designshare&utm_medium=link2&utm_source=sharebutton
# 予測部分を差し替えて使ってください
import pandas as pd
import calendar
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

plt.rcParams["font.family"] = "Hiragino Sans"

# === データ読み込み ===
df = pd.read_csv("2025_june_prediction.csv", encoding="utf-8-sig")
df["date"] = pd.to_datetime(df["date"])
df["day"] = df["date"].dt.day

# === 混雑スコア計算関数 ===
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

# === スコアに対応する色とラベル ===
score_colors = {
    1: "#b39ddb", 2: "#64b5f6", 3: "#4fc3f7", 4: "#00bcd4",
    5: "#4caf50", 6: "#cddc39", 7: "#ffeb3b", 8: "#ff9800",
    9: "#ef5350", 10: "#d32f2f"
}
score_labels = {
    1: "閑散", 2: "やや空いている", 3: "普通", 4: "やや混雑", 5: "混雑",
    6: "大変混雑", 7: "非常に混雑", 8: "極めて混雑", 9: "危険な混雑", 10: "最大混雑"
}

# === カレンダー情報 ===
month_days = calendar.monthcalendar(2025, 6)
car_map = df.set_index("day")[["predicted_car", "predicted_people", "score"]].to_dict("index")

# === 描画設定 ===
fig, ax = plt.subplots(figsize=(10, 20))  # ← 縦長に調整
ax.set_axis_off()

# === 表データ構築 ===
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
                row_data.append(
                    f"{day}\n"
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
table.auto_set_font_size(False)
table.set_fontsize(14)
table.scale(1.2, 5.5)  # ← 縦幅をさらに拡張

# === タイトルなど ===
plt.title("白川村混雑度AI予測カレンダー（2025年6月）", fontsize=18, pad=20)
plt.tight_layout()
plt.savefig("calendar_output_june2025_vertical.png")
plt.show()
