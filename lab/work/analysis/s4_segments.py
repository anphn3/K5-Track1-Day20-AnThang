"""Chặng 4 · Phân nhóm theo số đếm hành vi + xuất log 4 pro user để đọc.

Chạy: python work/analysis/s4_segments.py [HV... HV... HV... HV...]
  - Không truyền mã: in bảng đặc trưng, chia nhóm, gợi ý ứng viên pro user.
  - Truyền 4 mã ma_hv: xuất toàn bộ log của 4 người đó vào work/_private/pro_users/ để đọc.
Ra: out/learner_features.csv (mã giả + số đếm, không chữ), out/segments_summary.csv,
    out/segments_compare.csv (cột KHÔNG dùng để chia nhóm → tránh lỗi vòng lặp)

Phạm vi: người hoạt động trong cửa sổ chung 07/10–30/11 (cùng mẫu số với dashboard).
LUẬT CHIA (chỉ dùng 3 trục: độ đều đặn, mức chủ động với AI, Sổ hiểu bài):
  1_ghe_qua       : hoạt động < 2 tuần khác nhau HOẶC < 3 ngày
  3_hoc_chu_dong  : không phải ghé qua VÀ (tin tự viết + trả lời bạn học AI ≥ 5 HOẶC viết ≥ 1 ý trong sổ)
  2_hoc_deu       : còn lại (quay lại đều nhưng ít chủ động với AI)
KHÔNG dùng để chia, chỉ dùng để SO SÁNH: video xem hết, % video đã mở được xem hết, tin bấm nút,
  độ sâu nhãn A (mẫu 300), số lần nhờ Snoop nhận xét lại.
"""
import sys

import pandas as pd

from common import DECISIONS, OUT, PRIVATE, WORK, chat_with_flags, clean, in_window, load, save

# ---- Đặc trưng mỗi người (chỉ số đếm, trong cửa sổ chung) ------------------
ev = pd.concat([in_window(clean(load(k)))[["ma_hv", "_t"]] for k in DECISIONS["active_sources"]]).dropna()
ev["_date"] = ev["_t"].dt.normalize()
ev["_week"] = ev["_t"].dt.to_period("W")
days = ev.drop_duplicates(["ma_hv", "_date"]).groupby("ma_hv").size().rename("so_ngay_hoat_dong")
weeks = ev.drop_duplicates(["ma_hv", "_week"]).groupby("ma_hv").size().rename("so_tuan_hoat_dong")
if not (OUT / "video_views_pair.csv").exists():
    sys.exit("Chạy s2_forks.py trước (cần out/video_views_pair.csv)")
vv = pd.read_csv(OUT / "video_views_pair.csv", encoding="utf-8-sig")
vid_done = vv[vv["xem_het"]].groupby("ma_hv").size().rename("so_video_xem_het")
vid_open = vv.groupby("ma_hv").size().rename("so_video_da_mo")
c = in_window(chat_with_flags())
chat_self = c[~c["is_passive"]].groupby("ma_hv").size().rename("tin_tu_viet")
chat_btn = c[c["is_passive"]].groupby("ma_hv").size().rename("tin_bam_nut_hoac_chep")
reply_ai = c[(c["kieu"] == "reply") & ~c["is_passive"]].groupby("ma_hv").size().rename("tra_loi_ban_hoc_ai")
nb = in_window(clean(load("07")))
nb_y = nb.groupby("ma_hv").size().rename("so_y_so_hieu_bai")
nb_rv = pd.to_numeric(nb["so_lan_nho_nhan_xet"], errors="coerce").groupby(nb["ma_hv"]).sum().rename("lan_nho_nhan_xet")

f = pd.concat([days, weeks, vid_open, vid_done, chat_self, chat_btn, reply_ai, nb_y, nb_rv], axis=1).fillna(0)
f = f.loc[days.index]                     # chỉ người hoạt động trong cửa sổ chung
f = f.join(load("01").set_index("ma_hv")[["nhom_lop"]])
f["tin_tu_viet_khong_tinh_reply"] = f["tin_tu_viet"] - f["tra_loi_ban_hoc_ai"]

# ---- Luật chia nhóm ---------------------------------------------------------
T = {
    "min_tuan": 2,        # nhịp đo = tuần (Chặng 1) → quay lại ở ≥ 2 tuần khác nhau
    "min_ngay": 3,        # và ≥ 3 ngày (trung vị 1 ngày/tuần → 3 ngày ≈ hơn mức một người bình thường)
    "chu_dong_ai": 5,     # tin tự viết (đã gồm trả lời bạn học AI, bỏ tin bấm nút/chép) ≥ 5 ≈ top 10%
    "so_hieu_bai": 1,     # ≥ 1 ý trong sổ
}


def segment(r) -> str:
    if r.so_tuan_hoat_dong < T["min_tuan"] or r.so_ngay_hoat_dong < T["min_ngay"]:
        return "1_ghe_qua"
    if (r.tin_tu_viet >= T["chu_dong_ai"]) or (r.so_y_so_hieu_bai >= T["so_hieu_bai"]):
        return "3_hoc_chu_dong"
    return "2_hoc_deu"


f["nhom"] = f.apply(segment, axis=1)
save(f.reset_index(names="ma_hv"), "learner_features.csv")
print("Phân bố tin tự viết (người có ≥1 tin):", f.loc[f.tin_tu_viet > 0, "tin_tu_viet"].quantile([.5, .75, .9]).to_dict())

# Độ sâu nhãn A (mẫu 300 tin, model) theo nhóm
lab_p = WORK / "3-labeling" / "labels.csv"
depth = None
if lab_p.exists():
    lab = pd.read_csv(lab_p).merge(load("05")[["ma_tin", "ma_hv"]], on="ma_tin")
    lab["nhom"] = lab["ma_hv"].map(f["nhom"])
    lab = lab.dropna(subset=["nhom"])
    lab["sau"] = lab["nhan_A"].isin(["hoi_sau", "neu_y_rieng"])
    lab["bi_dong"] = lab["nhan_A"].isin(["bam_nut", "dap_ngan"])
    lab["khong_ve_bai"] = lab["nhan_A"].isin(["coc_loc", "ngoai_bai"])
    depth = lab.groupby("nhom").agg(tin_trong_mau300=("sau", "size"), pct_tin_sau=("sau", "mean"),
                                    pct_tin_bi_dong=("bi_dong", "mean"), pct_tin_khong_ve_bai=("khong_ve_bai", "mean")).round(3)

summ = f.groupby("nhom").agg(
    so_nguoi=("so_ngay_hoat_dong", "size"),
    ngay_tb=("so_ngay_hoat_dong", "mean"),
    tuan_tb=("so_tuan_hoat_dong", "mean"),
    tin_tu_viet_tb=("tin_tu_viet", "mean"),
    tra_loi_ai_tb=("tra_loi_ban_hoc_ai", "mean"),
    pct_dung_so=("so_y_so_hieu_bai", lambda s: (s > 0).mean()),
).round(2)
summ["pct_nguoi_hoat_dong"] = (summ["so_nguoi"] / summ["so_nguoi"].sum()).round(3)

# So sánh trên các cột KHÔNG dùng để chia
cmp_ = f.groupby("nhom").agg(
    video_mo_tb=("so_video_da_mo", "mean"),
    video_xem_het_tb=("so_video_xem_het", "mean"),
    video_xem_het_trung_vi=("so_video_xem_het", "median"),
    tin_bam_nut_hoac_chep_tb=("tin_bam_nut_hoac_chep", "mean"),
).round(2)
done_rate = f.assign(r=f["so_video_xem_het"] / f["so_video_da_mo"].where(f["so_video_da_mo"] > 0)) \
    .groupby("nhom")["r"].mean().round(3).rename("pct_video_da_mo_duoc_xem_het_tb")
cmp_ = cmp_.join(done_rate)
if depth is not None:
    cmp_ = cmp_.join(depth)
print("\n== Bảng chia nhóm ==\n", summ.to_string())
print("\n== So sánh trên cột KHÔNG dùng để chia ==\n", cmp_.to_string())
save(summ.reset_index(), "segments_summary.csv")
save(cmp_.reset_index(), "segments_compare.csv")

pro = f[f["nhom"] == "3_hoc_chu_dong"].sort_values(["tin_tu_viet", "so_ngay_hoat_dong"], ascending=False)
print("\nNhóm lớp của nhóm 3:", pro["nhom_lop"].value_counts().to_dict())
print("\nỨng viên pro user (đã lọc test/UAT theo N1; kiểm lại nhom_lop):")
print(pro.head(15).to_string())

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
