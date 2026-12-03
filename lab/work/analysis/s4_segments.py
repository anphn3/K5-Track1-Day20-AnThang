"""Chặng 4 · Phân nhóm theo số đếm hành vi + xuất log 4 pro user để đọc.

Chạy: python work/analysis/s4_segments.py [HV... HV... HV... HV...]
  - Không truyền mã: in bảng đặc trưng, chia nhóm, gợi ý ứng viên pro user.
  - Truyền 4 mã ma_hv: xuất toàn bộ log của 4 người đó vào work/_private/pro_users/ để đọc.
Ra: out/learner_features.csv (mã giả + số đếm, không chữ), out/segments_summary.csv

LƯU Ý VÒNG LẶP: chỉ số dùng để CHIA nhóm thì không dùng để KẾT LUẬN nhóm khác nhau.
→ Bảng so sánh ba tính năng nên có cả những cột KHÔNG nằm trong luật chia.
"""
import sys

import pandas as pd

from common import DECISIONS, OUT, PRIVATE, chat_with_flags, clean, load, save

thr = DECISIONS["complete_threshold"]

# ---- Đặc trưng mỗi người (chỉ số đếm) --------------------------------------
days = pd.concat([clean(load(k))[["ma_hv", "_date"]] for k in DECISIONS["active_sources"]]) \
    .drop_duplicates().groupby("ma_hv").size().rename("so_ngay_hoat_dong")
if not (OUT / "video_views_pair.csv").exists():
    sys.exit("Chạy s2_forks.py trước (cần out/video_views_pair.csv)")
vv = pd.read_csv(OUT / "video_views_pair.csv", encoding="utf-8-sig")
vid_done = vv[vv["xem_het"]].groupby("ma_hv").size().rename("so_video_xem_het")
vid_open = vv.groupby("ma_hv").size().rename("so_video_da_mo")
c = chat_with_flags()
chat_self = c[~c["is_button"]].groupby("ma_hv").size().rename("tin_tu_viet")
chat_btn = c[c["is_button"]].groupby("ma_hv").size().rename("tin_bam_nut")
reply_ai = c[c["kieu"] == "reply"].groupby("ma_hv").size().rename("tra_loi_ban_hoc_ai")
nb = clean(load("07"))
nb_y = nb.groupby("ma_hv").size().rename("so_y_so_hieu_bai")
nb_rv = pd.to_numeric(nb["so_lan_nho_nhan_xet"], errors="coerce").groupby(nb["ma_hv"]).sum().rename("lan_nho_nhan_xet")

f = pd.concat([days, vid_open, vid_done, chat_self, chat_btn, reply_ai, nb_y, nb_rv], axis=1).fillna(0)
f = f.join(load("01").set_index("ma_hv")[["nhom_lop"]])
print(f.describe().round(1).to_string())

# ---- Luật chia nhóm: QUYẾT ĐỊNH (ngưỡng tạm, tự đặt lại) --------------------
T = {
    "ngay_deu": 4,        # TODO: ≥ bao nhiêu ngày thì là "quay lại đều"? (dựa vào nhịp Chặng 1)
    "chu_dong_ai": 5,     # TODO: tin tự viết + trả lời bạn học AI ≥ ?
    "so_hieu_bai": 1,     # TODO: ≥ ? ý trong sổ
}


def segment(r) -> str:
    if r.so_ngay_hoat_dong < T["ngay_deu"]:
        return "1_ghe_qua"
    if (r.tin_tu_viet + r.tra_loi_ban_hoc_ai >= T["chu_dong_ai"]) or (r.so_y_so_hieu_bai >= T["so_hieu_bai"]):
        return "3_hoc_chu_dong"
    return "2_hoc_deu"


f["nhom"] = f.apply(segment, axis=1)
save(f.reset_index(names="ma_hv"), "learner_features.csv")

summ = f.groupby("nhom").agg(
    so_nguoi=("so_ngay_hoat_dong", "size"),
    ngay_tb=("so_ngay_hoat_dong", "mean"),
    video_mo_tb=("so_video_da_mo", "mean"),
    video_xem_het_tb=("so_video_xem_het", "mean"),
    tin_tu_viet_tb=("tin_tu_viet", "mean"),
    tin_bam_nut_tb=("tin_bam_nut", "mean"),
    tra_loi_ai_tb=("tra_loi_ban_hoc_ai", "mean"),
    co_dung_so=("so_y_so_hieu_bai", lambda s: (s > 0).mean()),
).round(2)
summ["pct_nguoi_hoat_dong"] = (summ["so_nguoi"] / summ["so_nguoi"].sum()).round(3)
print("\n", summ.to_string())
save(summ.reset_index(), "segments_summary.csv")

pro = f[f["nhom"] == "3_hoc_chu_dong"].sort_values(["tin_tu_viet", "so_ngay_hoat_dong"], ascending=False)
print("\nỨng viên pro user (kiểm nhom_lop! loại tài khoản test/dev):")
print(pro.head(12).to_string())

# ---- Xuất log 4 pro user để đọc ---------------------------------------------
ids = [a for a in sys.argv[1:] if a.startswith("HV")]
if ids:
    d = PRIVATE / "pro_users"
    d.mkdir(exist_ok=True)
    for hv in ids:
        load("05").query("ma_hv == @hv").sort_values("_t").to_csv(d / f"{hv}_chat.csv", index=False, encoding="utf-8-sig")
        load("04").query("ma_hv == @hv").sort_values("_t").to_csv(d / f"{hv}_video.csv", index=False, encoding="utf-8-sig")
        load("07").query("ma_hv == @hv").to_csv(d / f"{hv}_notebook.csv", index=False, encoding="utf-8-sig")
        load("08").query("ma_hv == @hv").sort_values("_t").to_csv(d / f"{hv}_notebook_events.csv", index=False, encoding="utf-8-sig")
    print(f"\nĐã xuất log của {ids} → {d} (KHÔNG push). Gắn nhãn A cho mọi tin, chấm 5 câu trả lời AI/người.")
