import pandas as pd
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# === 学習用データの読み込み ===
train_df = pd.read_csv("hour_train1.csv")

# === 特徴量と目的変数に分割 ===
X = train_df.drop(columns=["Unnamed: 0", "date", "car"])
y = train_df["car"]

# === 学習・検証データに分割 ===
X_train, X_valid, y_train, y_valid = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# === LightGBM用データセットの作成 ===
train_data = lgb.Dataset(X_train, label=y_train)
valid_data = lgb.Dataset(X_valid, label=y_valid)

# === ハイパーパラメータ設定 ===
params = {
    "objective": "regression",
    "metric": "rmse",
    "verbosity": -1,
    "seed": 42
}

# === モデル学習 ===
model = lgb.train(
    params,
    train_data,
    valid_sets=[valid_data],
    num_boost_round=100,
    callbacks=[
        lgb.early_stopping(stopping_rounds=10),
        lgb.log_evaluation(period=10)
    ]
)

# === 評価（RMSEとR²） ===
y_pred = model.predict(X_valid)
rmse = np.sqrt(mean_squared_error(y_valid, y_pred))
r2 = r2_score(y_valid, y_pred)

print("✅ モデルの評価結果")
print(f"RMSE（平均平方二乗誤差の平方根）: {rmse:.2f}")
print(f"R²（決定係数）                 : {r2:.3f}")

# === 本番用テストデータで予測（未来予測） ===
test_df = pd.read_csv("hour_test1_250608.csv")
test_df["date"] = pd.to_datetime(test_df["date"])
X_submit = test_df[X.columns]  # 特徴量だけ抽出
y_submit = model.predict(X_submit)

# 結果をDataFrameに追加
test_df["predicted_car"] = y_submit
test_df["predicted_people"] = (y_submit * 2.73).round().astype(int)

# === 2025年6月のみを抽出して保存 ===
june_df = test_df[
    (test_df["date"].dt.year == 2025) & (test_df["date"].dt.month == 6)
]
june_df[["date", "predicted_car", "predicted_people"]].to_csv(
    "2025_june_prediction.csv", index=False
)

print("✅ 2025年6月の予測結果を保存しました → 2025_june_prediction.csv")

# === 特徴量重要度の可視化と保存 ===
importance_df = pd.DataFrame({
    "feature": model.feature_name(),
    "importance": model.feature_importance(importance_type="split")
}).sort_values(by="importance", ascending=False)

# 可視化（上位20個）
plt.figure(figsize=(10, 6))
sns.barplot(data=importance_df.head(20), x="importance", y="feature")
plt.title("📊 Feature Importance (Top 20)")
plt.xlabel("Importance (Split Count)")
plt.tight_layout()
plt.show()

# CSV出力
importance_df.to_csv("feature_importance.csv", index=False)
print("✅ 特徴量重要度を feature_importance.csv に保存しました")
