"""Chặng 1 · Bước 3 · Quan sát nhịp từ data.

Chạy: python work/analysis/s1_rhythm.py
Ra: out/rhythm_daily.png, out/rhythm_weekday_hour.png, out/rhythm_dayN_vs_date.png
Câu cần trả lời trong 1-product.md: người học vào theo đợt hay rải đều? Nội dung ngày học N được xem vào những ngày nào?
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from common import OUT, clean, load, save

frames = []
for k in ["02", "04", "05"]:
    df = clean(load(k))[["ma_hv", "_t", "_date"]]
    df["src"] = k
    frames.append(df)
ev = pd.concat(frames).dropna(subset=["_t"])

# 1) Số người hoạt động theo ngày
daily = ev.groupby("_date")["ma_hv"].nunique().rename("nguoi_hoat_dong").reset_index()
save(daily, "rhythm_daily.csv")
fig, ax = plt.subplots(figsize=(12, 3.5))
ax.bar(daily["_date"], daily["nguoi_hoat_dong"], width=0.9)
ax.set_title("Số người có dấu vết (02, 04, 05) theo ngày — đã lọc theo DECISIONS")
ax.set_ylabel("người")
fig.tight_layout(); fig.savefig(OUT / "rhythm_daily.png", dpi=120); plt.close(fig)

# 2) Thứ trong tuần × giờ
ev["thu"] = ev["_t"].dt.day_of_week  # 0 = Thứ Hai
ev["gio"] = ev["_t"].dt.hour
hm = ev.groupby(["thu", "gio"])["ma_hv"].nunique().unstack(fill_value=0)
fig, ax = plt.subplots(figsize=(10, 3.2))
im = ax.imshow(hm, aspect="auto", cmap="Blues")
ax.set_yticks(range(7), ["T2", "T3", "T4", "T5", "T6", "T7", "CN"])
ax.set_xticks(range(0, 24, 2)); ax.set_xlabel("giờ (VN)")
ax.set_title("Số lượt người×giờ có hoạt động, theo thứ và giờ")
fig.colorbar(im); fig.tight_layout(); fig.savefig(OUT / "rhythm_weekday_hour.png", dpi=120); plt.close(fig)

# 3) Nội dung ngày học N được xem vào ngày nào (từ 04, video_opened)
v = clean(load("04"))
v = v[v["su_kien"] == "video_opened"].dropna(subset=["ngay_hoc"])
dn = v.groupby(["ngay_hoc", "_date"])["ma_hv"].nunique().rename("nguoi").reset_index()
save(dn, "rhythm_dayN_vs_date.csv")
fig, ax = plt.subplots(figsize=(12, 4.5))
ax.scatter(dn["_date"], dn["ngay_hoc"], s=dn["nguoi"] * 2, alpha=0.5)
ax.set_ylabel("ngay_hoc (nội dung)"); ax.set_title("Nội dung ngày học N được mở vào ngày lịch nào (cỡ chấm = số người)")
fig.tight_layout(); fig.savefig(OUT / "rhythm_dayN_vs_date.png", dpi=120); plt.close(fig)

# 4) Mỗi người hoạt động bao nhiêu ngày khác nhau, khoảng cách giữa các ngày
per = ev.groupby("ma_hv")["_date"].apply(lambda s: sorted(s.unique()))
gaps = per.map(lambda d: pd.Series(d).diff().dt.days.dropna().tolist()).explode().dropna()
print("Số ngày hoạt động mỗi người:\n", per.map(len).describe().round(1).to_string())
print("\nKhoảng cách (ngày) giữa hai ngày hoạt động liên tiếp:\n", gaps.astype(float).describe().round(1).to_string())
print("\nTODO: viết 1 quan sát vào 1-product.md, mục 'Kết luận nhịp'.")
