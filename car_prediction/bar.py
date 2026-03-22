import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Mac標準の日本語フォント
plt.rcParams["font.family"] = "Hiragino Sans"

# 色とラベル定義
score_colors = {
    1: "#b39ddb", 2: "#64b5f6", 3: "#4fc3f7", 4: "#00bcd4",
    5: "#4caf50", 6: "#cddc39", 7: "#ffeb3b", 8: "#ff9800",
    9: "#ef5350", 10: "#d32f2f"
}
score_labels = {
    1: "閑散", 2: "やや空いている", 3: "普通", 4: "やや混雑", 5: "混雑",
    6: "大変混雑", 7: "非常に混雑", 8: "極めて混雑", 9: "危険な混雑", 10: "最大混雑"
}

# プロット作成
fig, ax = plt.subplots(figsize=(12, 2.5))
ax.axis("off")

# 2行5列の凡例
for i in range(10):
    score = i + 1
    label = f"{score}: {score_labels[score]}"
    row = 0 if i < 5 else 1
    col = i % 5
    x = 0.05 + col * 0.19
    y = 0.7 if row == 0 else 0.3

    # 四角
    ax.add_patch(
        mpatches.Rectangle((x, y - 0.05), 0.03, 0.1, color=score_colors[score])
    )
    # 黒いテキスト
    ax.text(x + 0.04, y, label, va='center', ha='left', fontsize=14, color="black")

# 保存と表示
plt.tight_layout()
plt.savefig("congestion_legend_square_mac.png", dpi=150, bbox_inches="tight")
plt.show()
