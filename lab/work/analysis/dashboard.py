"""Dựng dashboard 3 phần thành MỘT ảnh: work/dashboard/dashboard.png

Chạy: python work/analysis/dashboard.py   (sau s2_forks, s2_feature_tables, s4_segments)
Đọc:
  A · work/dashboard/kpi.csv          ← 6 thẻ (con số, định nghĩa, mẫu số, so với gì)
  B · out/video_dropoff.csv, out/chat_positions.csv, out/notebook_daily.csv
  C · out/segments_summary.csv, out/segments_compare.csv, out/learner_features.csv
Mỗi biểu đồ có tiêu đề là MỘT câu hỏi. Màu theo bảng màu tham chiếu (thứ tự cố định, không xoay vòng).
"""
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import OUT, WORK

DASH = WORK / "dashboard"
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
SEG_NAME = {"1_ghe_qua": "Ghé qua", "2_hoc_deu": "Học đều", "3_hoc_chu_dong": "Học chủ động"}
SEG_COL = {k: CAT[i] for i, k in enumerate(SEG_NAME)}

plt.rcParams.update({
    "font.size": 9, "text.color": INK, "axes.labelcolor": INK2, "axes.edgecolor": "#bbbbbb",
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left", "legend.frameon": False,
})


def read(p):
    return pd.read_csv(p, encoding="utf-8-sig") if p.exists() else None


def title(ax, q, sub):
    ax.set_title(q, pad=10 + 10 * (sub.count("\n") + 1))
    ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=7.5, color=INK2, va="bottom")


fig = plt.figure(figsize=(18, 17), facecolor="white")
subA, subB, subC = fig.subfigures(3, 1, height_ratios=[1.0, 1.25, 1.15], hspace=0.04)
fig.suptitle("Preclass · Dashboard sản phẩm", fontsize=17, fontweight="bold", x=0.02, ha="left", y=1.035)
fig.text(0.02, 1.012, "Cửa sổ chung 07/10–30/11/2026 · đã lọc 84 tài khoản dev / coach / không ghi nhóm / UAT / red-team "
         "(2115 → 2031 tài khoản; 584 người hoạt động) · luật đo ở work/analysis/common.py (DECISIONS)",
         fontsize=9, color=INK2)

# ---------------- A · Tổng quan --------------------------------------------
kpi = read(DASH / "kpi.csv")
gA = subA.add_gridspec(1, 6, wspace=0.12, left=0.02, right=0.98, top=0.86, bottom=0.03)
subA.text(0.02, 0.95, "A · Tổng quan: sản phẩm có giúp người học học chủ động không? (sếp đọc trong 30 giây)",
          fontsize=13, fontweight="bold")
for i in range(6):
    ax = subA.add_subplot(gA[0, i]); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(True); s.set_color("#d0d0d0")
    if kpi is None or i >= len(kpi):
        continue
    r = kpi.iloc[i].fillna("")
    tag = str(r["output_hay_outcome"])
    ax.text(0.06, 0.93, tag.upper(), fontsize=7, va="top", color=INK2, fontweight="bold")
    ax.add_patch(plt.Rectangle((0, 0.965), 1, 0.035, transform=ax.transAxes,
                               color=CAT[2] if tag.startswith("outcome") else "#cccccc", clip_on=False))
    ax.text(0.06, 0.86, textwrap.fill(str(r["the"]), 28), fontsize=9.5, fontweight="bold", va="top")
    num, frac = (str(r["con_so"]).split(" = ") + [""])[:2][::-1] if " = " in str(r["con_so"]) else (str(r["con_so"]), "")
    ax.text(0.06, 0.62, num, fontsize=26, fontweight="bold", va="center")
    ax.text(0.06, 0.51, frac, fontsize=8.5, va="center", color=INK2)
    ax.text(0.06, 0.44, textwrap.fill(str(r["dinh_nghia"]), 40), fontsize=7.5, va="top", color=INK)
    ax.text(0.06, 0.03, textwrap.fill(f"Mẫu số: {r['mau_so']}", 46) + "\n" + textwrap.fill(f"So với: {r['so_voi']}", 46),
            fontsize=7, va="bottom", color=INK2, linespacing=1.35)

# ---------------- B · Theo tính năng ----------------------------------------
gB = subB.add_gridspec(1, 3, wspace=0.22, left=0.05, right=0.98, top=0.78, bottom=0.1)
subB.text(0.02, 0.95, "B · Ba tính năng: video, trợ giảng AI, Sổ hiểu bài", fontsize=13, fontweight="bold")
ax = subB.add_subplot(gB[0, 0])
d = read(OUT / "video_dropoff.csv")
if d is not None:
    y = d["so_luot_con_xem"] / d["mau_so_luot"] * 100
    ax.plot(d["pct_video"], y, color=CAT[0], lw=2)
    ax.fill_between(d["pct_video"], y, color=CAT[0], alpha=0.08, lw=0)
    for x in (0, 50, 90):
        ax.annotate(f"{y[x]:.0f}%", (x, y[x]), textcoords="offset points", xytext=(4, 6), fontsize=8, color=INK)
        ax.plot(x, y[x], "o", ms=5, color=CAT[0], mec="white", mew=1.5)
    ax.set_ylim(0, 100); ax.set_xlim(0, 100)
    ax.set_xlabel("vị trí trong video (% độ dài)"); ax.set_ylabel("% cặp người×video đã phát tới đoạn này")
    title(ax, "B1 · Video: người học rời video ở đoạn nào?",
          f"n = {int(d['mau_so_luot'][0])} cặp người×video đã mở · {100 - y[0]:.0f}% cặp chưa phát giây nào (mở rồi đóng)")

ax = subB.add_subplot(gB[0, 1])
c = read(OUT / "chat_positions.csv")
if c is not None:
    c = c[c["kenh"] == "video_question"].copy()
    c["pos"] = pd.to_numeric(c["vi_tri_trong_video_giay"], errors="coerce")
    has = c.dropna(subset=["pos"])
    bins = np.arange(0, has["pos"].quantile(0.98) + 30, 30)
    for k, (flag, lab) in enumerate(((False, "tự viết"), (True, "bấm nút / chép câu gợi ý"))):
        h, e = np.histogram(has.loc[has["is_passive"] == flag, "pos"], bins=bins)
        ax.plot(e[:-1] / 60, h, color=CAT[k], lw=2, label=f"{lab} (n={int((has['is_passive'] == flag).sum())})",
                drawstyle="steps-post")
    ax.set_xlabel("phút trong video (gom 30 giây)"); ax.set_ylabel("số tin")
    ax.legend(fontsize=8, loc="upper right")
    title(ax, "B2 · Trợ giảng AI: người học hỏi ở phút nào của video?",
          f"tin hỏi trong video có ghi vị trí, n = {len(has)} · nhiều tin ở giây 0 = hỏi khi chưa phát video")

ax = subB.add_subplot(gB[0, 2])
n = read(OUT / "notebook_daily.csv")
if n is not None:
    x = pd.to_datetime(n["ngay"])
    for k, (col, lab) in enumerate((("nguoi_mo_so", "mở sổ"), ("nguoi_viet", "viết ≥1 ý"),
                                     ("nguoi_viet_lai_sau_nhan_xet", "nhờ nhận xét lần ≥2"))):
        ax.plot(x, n[col], color=CAT[k], lw=2, marker="o", ms=4, mec="white", mew=1, label=lab)
    pk = n["nguoi_mo_so"].idxmax()
    ax.annotate(f"{x[pk]:%d/%m}: {n['nguoi_mo_so'][pk]} người mở,\nchỉ {n['nguoi_viet'][pk]} người viết",
                (x[pk], n["nguoi_mo_so"][pk]), xytext=(-120, -8), textcoords="offset points", fontsize=7.5,
                color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
    ax.tick_params(axis="x", labelsize=7.5)
    ax.set_ylabel("số người / ngày"); ax.legend(fontsize=8, loc="upper left")
    title(ax, "B3 · Sổ hiểu bài: người mở sổ có viết và sửa ý không?",
          "từ ngày ra mắt 17/11 · cả giai đoạn: 109 người mở, 21 viết, 12 viết lại sau nhận xét")

# ---------------- C · Phân nhóm ---------------------------------------------
gC = subC.add_gridspec(1, 6, wspace=0.45, left=0.06, right=0.98, top=0.74, bottom=0.1,
                       width_ratios=[1.7, 1, 1, 1, 1, 0.01])
subC.text(0.02, 0.95, "C · Phân nhóm người học: chia theo độ đều đặn + mức chủ động, rồi so trên cột KHÔNG dùng để chia",
          fontsize=13, fontweight="bold")
sg, cmp_, lf = read(OUT / "segments_summary.csv"), read(OUT / "segments_compare.csv"), read(OUT / "learner_features.csv")
if sg is not None and cmp_ is not None:
    order = list(SEG_NAME)
    sg = sg.set_index("nhom").loc[order]; cmp_ = cmp_.set_index("nhom").loc[order]
    names = [SEG_NAME[k] for k in order]; cols = [SEG_COL[k] for k in order]

    ax = subC.add_subplot(gC[0, 0])
    ax.barh(names[::-1], sg["so_nguoi"][::-1], color=cols[::-1], height=0.55)
    for i, k in enumerate(order[::-1]):
        ax.text(sg.loc[k, "so_nguoi"], i, f"  {int(sg.loc[k, 'so_nguoi'])} người ({sg.loc[k, 'pct_nguoi_hoat_dong']:.0%})",
                va="center", fontsize=8.5)
    ax.set_xlim(0, sg["so_nguoi"].max() * 1.45); ax.grid(axis="y", visible=False)
    ax.set_xlabel("số người")
    title(ax, "C1 · Người học chia thành những nhóm nào?",
          f"n = {int(sg['so_nguoi'].sum())} người hoạt động · ghé qua: <2 tuần hoặc <3 ngày;\n"
          "chủ động: ≥5 tin tự viết hoặc ≥1 ý trong sổ")

    panels = [
        ("C2 · Video đã mở được\nxem hết bao nhiêu?", cmp_["pct_video_da_mo_duoc_xem_het_tb"] * 100, "{:.0f}%",
         "% video đã mở được xem hết (TB mỗi người)", "KHÔNG dùng để chia"),
        ("C3 · Bấm nút / chép\nbao nhiêu tin?", cmp_["tin_bam_nut_hoac_chep_tb"], "{:.1f}",
         "tin bấm nút hoặc chép câu gợi ý / người", "KHÔNG dùng để chia"),
        ("C4 · Tự viết cho AI\nbao nhiêu tin?", sg["tin_tu_viet_tb"], "{:.1f}",
         "tin tự viết / người", "cột DÙNG để chia (chỉ mô tả)"),
        ("C5 · Bao nhiêu người\nviết Sổ hiểu bài?", sg["pct_dung_so"] * 100, "{:.0f}%",
         "% người viết ≥1 ý trong sổ", "cột DÙNG để chia (chỉ mô tả)"),
    ]
    for j, (q, vals, fmt, ylab, note) in enumerate(panels):
        ax = subC.add_subplot(gC[0, 1 + j])
        b = ax.bar(range(3), vals.values, color=cols, width=0.6)
        for xi, v in enumerate(vals.values):
            ax.text(xi, v, fmt.format(v), ha="center", va="bottom", fontsize=8.5)
        ax.set_xticks(range(3)); ax.set_xticklabels(["Ghé\nqua", "Học\nđều", "Học chủ\nđộng"], fontsize=8)
        ax.set_ylim(0, max(vals.values) * 1.25); ax.grid(axis="x", visible=False)
        ax.set_ylabel(ylab, fontsize=7.5)
        title(ax, q, note)

out = DASH / "dashboard.png"
fig.savefig(out, dpi=110, bbox_inches="tight", facecolor="white")
print(f"  → đã lưu {out}")
