"""Chặng 2 · Bước 5 · Bảng tổng hợp cho phần B của dashboard (theo tính năng).

Chạy: python work/analysis/s2_feature_tables.py   (cần chạy s2_forks.py trước để có video_views_pair.csv)
Ra (đều là bảng ĐÃ TỔNG HỢP / không có chữ người học, được push):
  out/video_dropoff.csv     % độ dài video (0–100) × số lượt (người×video) còn đang xem tới mốc đó
  out/chat_positions.csv    mỗi tin: ngay_hoc, giây trong video, kênh, kiểu, is_button (KHÔNG có chữ)
  out/notebook_daily.csv    theo ngày từ 17/11: số người mở sổ, viết, nhờ nhận xét lại
"""
import numpy as np
import pandas as pd

from common import DECISIONS, chat_with_flags, clean, in_window, load, save, video_views

# ---- Video: bỏ dở ở đâu ------------------------------------------------------
vv = video_views("pair")
vv = in_window(vv.rename(columns={"t_first": "_t"}))      # cùng mẫu số 4909 cặp với thẻ "% cặp xem hết"
vv = vv[vv["do_dai_giay"].notna()]
grid = np.arange(0, 101)
counts = np.zeros_like(grid)
for merged, dur in zip(vv["merged"], vv["do_dai_giay"]):
    pts = grid / 100 * dur
    covered = np.zeros(len(grid), dtype=bool)
    for a, b in merged:
        covered |= (pts >= a) & (pts <= b)
    counts += covered
save(pd.DataFrame({"pct_video": grid, "so_luot_con_xem": counts, "mau_so_luot": len(vv)}),
     "video_dropoff.csv")
# TODO: tách theo ngay_hoc hoặc theo video để thấy video nào tụt sớm

# ---- Trợ giảng AI: hỏi lúc nào, ở đâu ---------------------------------------
c = in_window(chat_with_flags())                              # cùng cửa sổ chung với dashboard
pos = c[["ma_tin", "ngay_hoc", "video", "vi_tri_trong_video_giay", "kenh", "kieu", "is_button", "is_copy", "is_passive", "_t"]]
save(pos, "chat_positions.csv")
# QUYẾT ĐỊNH: thẻ "dùng trợ giảng AI" có tính tin bấm nút (is_button) không? Có tính kieu=reply không?
print("Tin bấm nút:", int(c["is_button"].sum()), "/", len(c))
print("Người có ≥1 tin (mọi loại):", c["ma_hv"].nunique(),
      " · người có ≥1 tin TỰ VIẾT (bỏ nút + tin chép):", c.loc[~c["is_passive"], "ma_hv"].nunique())

# ---- Sổ hiểu bài: từ ngày ra mắt ---------------------------------------------
launch = pd.Timestamp(DECISIONS["notebook_launch"])
e = clean(load("08"))
w = clean(load("07"))
days = pd.date_range(launch, "2026-11-30")
nb = pd.DataFrame({"ngay": days})
nb["nguoi_mo_so"] = [e[(e["_date"] == d) & (e["su_kien"] == "so_hieu_bai_opened")]["ma_hv"].nunique() for d in days]
nb["nguoi_viet"] = [w[w["_date"] == d]["ma_hv"].nunique() for d in days]
rv = e[e["su_kien"] == "so_hieu_bai_reviewed"].copy()
rv["lan"] = pd.to_numeric(rv["lan_nho_nhan_xet"], errors="coerce")
nb["nguoi_nho_nhan_xet"] = [rv[rv["_date"] == d]["ma_hv"].nunique() for d in days]
nb["nguoi_viet_lai_sau_nhan_xet"] = [rv[(rv["_date"] == d) & (rv["lan"] >= 2)]["ma_hv"].nunique() for d in days]
save(nb, "notebook_daily.csv")
print(nb.to_string(index=False))
