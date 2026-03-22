import pandas as pd
import jpholiday

# 日付範囲を生成
dates = pd.date_range(start="2025-06-01", end="2025-06-30")
df = pd.DataFrame({"date": dates})

# 基本情報
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month
df["day"] = df["date"].dt.day
df["week"] = df["date"].dt.isocalendar().week

# 祝日判定
df["holiday"] = df["date"].apply(lambda d: int(jpholiday.is_holiday(d)))

# 曜日ワンホット（day_of_week_0〜6）
for i in range(7):
    df[f"day_of_week_{i}"] = (df["date"].dt.dayofweek == i).astype(int)

# 曜日フラグ（Mon〜Sun）
weekdays = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
for i, day in enumerate(weekdays):
    df[day] = (df["date"].dt.dayofweek == i).astype(int)

# イベント・気象系は 0 で初期化（必要に応じて手入力）
static_cols = [
    "highest", "lowest", "wind",
    "lightup", "higurashi", "doburoku", "alpen", "kouyou", "japanet",
    "shogatsu", "goldenweek", "obon"
]
for col in static_cols:
    df[col] = 0

# 保存
df.to_csv("hour_test1.csv", index=False)
print("✅ hour_test1.csv を生成しました（2025年6月用予測入力）")
