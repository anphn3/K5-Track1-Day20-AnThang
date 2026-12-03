"""Dựng dashboard 3 phần thành MỘT ảnh: work/dashboard/dashboard.png

Chạy: python work/analysis/dashboard.py   (sau s2_forks, s2_feature_tables; phần C cần s4_segments)
Đọc:
  A · work/dashboard/kpi.csv          ← nhóm TỰ ĐIỀN 6 thẻ (con số, định nghĩa, mẫu số, so với gì)
  B · out/video_dropoff.csv, out/chat_positions.csv, out/notebook_daily.csv
  C · out/segments_summary.csv
Mỗi biểu đồ phải trả lời được một câu hỏi viết trong 1 dòng (sửa tiêu đề cho đúng câu hỏi của nhóm).
"""
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from common import OUT, WORK

DASH = WORK / "dashboard"


def read(p):
    return pd.read_csv(p, encoding="utf-8-sig") if p.exists() else None


fig = plt.figure(figsize=(18, 15))
gs = fig.add_gridspec(3, 6, height_ratios=[0.9, 1.4, 1.2], hspace=0.45, wspace=0.35)
fig.suptitle("Preclass · Dashboard sản phẩm (data 10/09–30/11/2026, đã lọc tài khoản theo DECISIONS)",
             fontsize=16, fontweight="bold", y=0.985)

# ---------------- A · Tổng quan --------------------------------------------
kpi = read(DASH / "kpi.csv")
for i in range(6):
    ax = fig.add_subplot(gs[0, i]); ax.set_xticks([]); ax.set_yticks([])
    if i == 0:
        ax.set_title("A · Tổng quan — sếp đọc trong 30 giây (tối đa 6 thẻ)", loc="left",
                     fontsize=13, fontweight="bold", pad=12)
    for s in ax.spines.values():
        s.set_color("#bbb")
    if kpi is None or i >= len(kpi):
        continue
    r = kpi.iloc[i].fillna("")
    ax.text(0.05, 0.88, textwrap.fill(str(r["the"]), 26), fontsize=10, fontweight="bold", va="top")
    ax.text(0.05, 0.58, str(r["con_so"]), fontsize=22, fontweight="bold", va="center", color="#1f4e8c")
    ax.text(0.05, 0.40, textwrap.fill(str(r["dinh_nghia"]), 34), fontsize=7.5, va="top")
    ax.text(0.05, 0.12, textwrap.fill(f"Mẫu số: {r['mau_so']} · So với: {r['so_voi']}", 38), fontsize=7, va="top", color="#555")
    ax.text(0.95, 0.95, str(r["output_hay_outcome"]), fontsize=7, ha="right", va="top", color="#a33")

# ---------------- B · Theo tính năng ----------------------------------------
ax = fig.add_subplot(gs[1, 0:2])
d = read(OUT / "video_dropoff.csv")
if d is not None:
    ax.plot(d["pct_video"], d["so_luot_con_xem"] / d["mau_so_luot"] * 100)
    ax.set_xlabel("% độ dài video"); ax.set_ylabel("% lượt (người×video) còn xem")
    ax.set_title(f"B1 · Video: người học bỏ dở ở đâu?\n(mẫu số = {int(d['mau_so_luot'][0])} lượt người×video)", fontsize=10)

ax = fig.add_subplot(gs[1, 2:4])
c = read(OUT / "chat_positions.csv")
if c is not None:
    for btn, col, lab in ((False, "#1f77b4", "tự viết"), (True, "#ff7f0e", "bấm nút")):
        s = c[c["is_button"] == btn]
        ax.scatter(s["vi_tri_trong_video_giay"], s["ngay_hoc"], s=6, alpha=0.4, c=col, label=lab)
    ax.set_xlabel("giây trong video"); ax.set_ylabel("ngày học"); ax.legend(fontsize=8)
    ax.set_title(f"B2 · Trợ giảng AI: người học hỏi ở đoạn nào?\n(mỗi chấm = 1 tin, n = {len(c)})", fontsize=10)

ax = fig.add_subplot(gs[1, 4:6])
n = read(OUT / "notebook_daily.csv")
if n is not None:
    x = pd.to_datetime(n["ngay"]).dt.strftime("%d/%m")
    for col, lab in (("nguoi_mo_so", "mở sổ"), ("nguoi_viet", "viết"), ("nguoi_viet_lai_sau_nhan_xet", "viết lại sau nhận xét")):
        ax.plot(x, n[col], marker="o", ms=3, label=lab)
    ax.tick_params(axis="x", rotation=60, labelsize=7); ax.legend(fontsize=8); ax.set_ylabel("người")
    ax.set_title("B3 · Sổ hiểu bài từ 17/11: ai dùng, dùng tới đâu?", fontsize=10)

# ---------------- C · Phân nhóm ---------------------------------------------
ax = fig.add_subplot(gs[2, 0:3])
sg = read(OUT / "segments_summary.csv")
if sg is not None:
    ax.barh(sg["nhom"], sg["so_nguoi"], color="#4c72b0")
    ax.set_xlim(0, sg["so_nguoi"].max() * 1.3)
    for i, (v, p) in enumerate(zip(sg["so_nguoi"], sg["pct_nguoi_hoat_dong"])):
        ax.text(v, i, f" {v} ({p:.0%})", va="center", fontsize=9)
    ax.set_title(f"C1 · Các nhóm người dùng (mẫu số = {int(sg['so_nguoi'].sum())} người hoạt động)", fontsize=10)
    ax2 = fig.add_subplot(gs[2, 3:6]); ax2.axis("off")
    cols = [c for c in sg.columns if c not in ("nhom",)]
    t = ax2.table(cellText=sg[cols].round(2).values, rowLabels=sg["nhom"], colLabels=[c.replace("_", "\n") for c in cols],
                  loc="center", cellLoc="center")
    t.auto_set_font_size(False); t.set_fontsize(7.5); t.scale(1, 2.4)
    for (row, _), cell in t.get_celld().items():
        if row == 0:
            cell.set_height(cell.get_height() * 2)
    ax2.set_title("C2 · Ba tính năng theo nhóm (trung bình mỗi người)", fontsize=10)
else:
    ax.axis("off"); ax.text(0, 0.5, "C · Phân nhóm: chạy s4_segments.py (Chặng 4)", fontsize=11)

out = DASH / "dashboard.png"
fig.savefig(out, dpi=110, bbox_inches="tight")
print(f"  → đã lưu {out}")
