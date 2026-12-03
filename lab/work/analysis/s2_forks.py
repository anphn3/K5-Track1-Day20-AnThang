"""Chặng 2 · Bước 2–3 · Năm ngã rẽ, mỗi ngã rẽ tính THEO HAI (hoặc ba) PHƯƠNG ÁN + bộ metric.

Chạy: python work/analysis/s2_forks.py
Ra:   out/forks.csv   (bảng "Năm ngã rẽ" trong 2-metrics-dashboard.md)
      out/metrics.csv (bảng metric + số cho thẻ KPI)
      out/video_views_pair.csv

Quy ước chung (để tử số và mẫu số cùng nhóm người, cùng khoảng thời gian):
  - Lọc tài khoản theo DECISIONS (N1).
  - "Người hoạt động" = có ≥1 dấu vết do người học tự làm (02, 04, 05, 07, 08)
    trong cửa sổ chung 07/10–30/11 (N2).
"""
import re

import pandas as pd

from common import (DECISIONS, chat_with_flags, clean, excluded_ids, in_window, load, pct, save,
                    video_views)

rows, metrics = [], []
W0, W1 = DECISIONS["common_window_start"], DECISIONS["window_end"]
LAUNCH = DECISIONS["notebook_launch"]
THR = DECISIONS["complete_threshold"]


def add(fork, option, value, note=""):
    rows.append({"nga_re": fork, "phuong_an": option, "so": value, "ghi_chu": note})
    print(f"[{fork}] {option}: {value}  {note}")


def metric(key, value, note=""):
    metrics.append({"metric": key, "so": value, "ghi_chu": note})
    print(f"  <M> {key}: {value}  {note}")


def active_ids(apply=True, windowed=True, sources=None, start=None):
    sources = sources or DECISIONS["active_sources"]
    ids = set()
    for k in sources:
        df = clean(load(k), apply)
        if windowed:
            df = in_window(df, start=start)
        ids |= set(df["ma_hv"])
    return ids


def self_chat(apply=True, windowed=True):
    c = chat_with_flags(apply)
    c = in_window(c) if windowed else c
    return c[~c["is_passive"]]


# ======================================================================== N1 · Lọc tài khoản
l = load("01")
n_all = len(l)
grp_ids = set(l.loc[l["nhom_lop"].isin(DECISIONS["exclude_groups"] + ["(không ghi)"]), "ma_hv"])
beh_ids = set(DECISIONS["exclude_learners"])
vv_nofilter = video_views("pair", apply_filter=False)
vv_nofilter = in_window(vv_nofilter.rename(columns={"t_first": "_t"}))
vv_nofilter = vv_nofilter[vv_nofilter["do_dai_giay"].notna()]


def n1_numbers(excl: set[str], tag: str):
    acc = n_all - len(excl & set(l["ma_hv"]))
    act = active_ids(False) - excl
    c = chat_with_flags(False)
    c = in_window(c[~c["ma_hv"].isin(excl)])
    cs = c[~c["is_passive"]]
    v = vv_nofilter[~vv_nofilter["ma_hv"].isin(excl)]
    top = cs.groupby("ma_hv").size().sort_values(ascending=False)
    top_grp = l.set_index("ma_hv").loc[top.index[:10], "nhom_lop"]
    add("N1", f"{tag}: số tài khoản", acc)
    add("N1", f"{tag}: người hoạt động (cửa sổ chung)", len(act))
    add("N1", f"{tag}: % người hoạt động có ≥1 tin tự viết cho AI",
        pct(len(set(cs["ma_hv"]) & act), len(act)))
    add("N1", f"{tag}: tin tự viết / người có tin", round(len(cs) / cs["ma_hv"].nunique(), 2))
    add("N1", f"{tag}: % cặp người×video xem hết", pct(int(v["xem_het"].sum()), len(v)))
    add("N1", f"{tag}: top-10 người nhắn nhiều nhất thuộc nhóm",
        ", ".join(f"{k}×{v}" for k, v in top_grp.value_counts().items()),
        f"#1 = {top.index[0]} ({top.iloc[0]} tin)")


n1_numbers(set(), "A · không lọc")
n1_numbers(grp_ids, "B · chỉ lọc theo tên nhóm (dev, labcoach-k3, (không ghi))")
n1_numbers(grp_ids | beh_ids, "C · lọc nhóm + 5 TK theo hành vi (CHỌN)")

# ======================================================================== N2 · Người hoạt động
a_full = active_ids(windowed=False)
a_win = active_ids()
a_win06 = active_ids(sources=DECISIONS["active_sources"] + ["06"])
a_sess = active_ids(sources=["02"])
chat_only = active_ids(sources=["05"]) - active_ids(sources=["02", "04"])
add("N2", "A · có dấu vết tự làm, TOÀN BỘ data 10/09–30/11", len(a_full),
    "trộn các file ghi từ ngày khác nhau")
add("N2", f"B · có dấu vết tự làm, cửa sổ chung {W0}–30/11 (CHỌN)", len(a_win))
add("N2", "C · như B nhưng tính cả 06 (lời bạn học AI hiện ra)", len(a_win06),
    f"+{len(a_win06 - a_win)} người chỉ 'được AI nói với'")
add("N2", "D · chỉ người có phiên app (02), cửa sổ chung", len(a_sess))
add("N2", "Người (cửa sổ chung) chỉ có chat mà không có phiên/video", len(chat_only),
    "vẫn tính là hoạt động: gửi tin là hành động thật")
# Ảnh hưởng tới một tỷ lệ: % dùng trợ giảng AI
cs_full, cs_win = self_chat(windowed=False), self_chat()
add("N2", "% dùng trợ giảng AI (tin tự viết) · A toàn bộ data",
    pct(len(set(cs_full["ma_hv"]) & a_full), len(a_full)))
add("N2", "% dùng trợ giảng AI (tin tự viết) · B cửa sổ chung (CHỌN)",
    pct(len(set(cs_win["ma_hv"]) & a_win), len(a_win)))
add("N2", "% dùng trợ giảng AI · SAI: tử số toàn bộ data / mẫu số chỉ người có phiên (02)",
    pct(len(set(cs_full["ma_hv"])), len(a_sess)), "tử, mẫu khác nhóm và khác kỳ → vô nghĩa")

# ======================================================================== N3 · Xem hết
for unit in ("open", "pair"):
    vv = video_views(unit)
    vv = in_window(vv.rename(columns={"t_first": "_t"}))
    vv = vv[vv["do_dai_giay"].notna()]
    n = len(vv)
    add("N3", f"[{unit}] A · có sự kiện video_ended", pct(int(vv["has_ended"].sum()), n))
    add("N3", f"[{unit}] B · đã phát KHÔNG trùng ≥ {THR:.0%}", pct(int((vv["cov"] >= THR).sum()), n))
    add("N3", f"[{unit}] B' · cộng thẳng (CÓ trùng) ≥ {THR:.0%}", pct(int((vv["raw_cov"] >= THR).sum()), n),
        f"{int((vv['raw_cov'] > 1.01).sum())} lượt > 100% → cộng trùng là sai")
    add("N3", f"[{unit}] C · không trùng + cắt phần phát nhanh hơn 2× đồng hồ ≥ {THR:.0%}"
        + (" (CHỌN)" if unit == "pair" else ""), pct(int((vv["cov_cap"] >= THR).sum()), n))
    if unit == "pair":
        vp = vv
        for t in (0.8, 0.95, 1.0):
            add("N3", f"[pair] độ nhạy: C với ngưỡng {t:.0%}", pct(int((vv["cov_cap"] >= t - 1e-9).sum()), n))
        add("N3", "[pair] có video_ended nhưng đã phát < 90%",
            int((vv["has_ended"] & (vv["cov"] < THR)).sum()),
            f"trong đó < 50%: {int((vv['has_ended'] & (vv['cov'] < .5)).sum())} (tua tới cuối)")
        add("N3", "[pair] đã phát ≥ 90% nhưng KHÔNG có video_ended",
            int((~vv["has_ended"] & (vv["cov"] >= THR)).sum()), "dừng trước giây cuối")
        add("N3", "[pair] B đạt nhưng C không đạt (phát nhanh hơn 2× đồng hồ)",
            int(((vv["cov"] >= THR) & (vv["cov_cap"] < THR)).sum()))
        per = vv.groupby("ma_hv")["xem_het"].any()
        add("N3", "% người (đã mở video) có ≥1 video xem hết theo C", pct(int(per.sum()), len(per)))
        save(vv.drop(columns=["merged"]).rename(columns={"_t": "t_first"}), "video_views_pair.csv")

# ======================================================================== N4 · Sổ hiểu bài
nb_open = set(clean(load("08")).query("su_kien == 'so_hieu_bai_opened'")["ma_hv"])
nb_write = set(clean(load("07"))["ma_hv"])
a_after = active_ids(start=LAUNCH)
acc_clean = n_all - len(excluded_ids())
for name, users in (("mở tab sổ", nb_open), ("viết ≥1 ý", nb_write)):
    add("N4", f"{name} / toàn bộ tài khoản (sau lọc)", pct(len(users), acc_clean))
    add("N4", f"{name} / người hoạt động cửa sổ chung (07/10–30/11)", pct(len(users & a_win), len(a_win)))
    add("N4", f"{name} / người hoạt động TỪ {LAUNCH}" + (" (CHỌN)" if name == "viết ≥1 ý" else ""),
        pct(len(users & a_after), len(a_after)))
add("N4", "viết ≥1 ý / người đã mở sổ (độ sâu phễu)", pct(len(nb_write & nb_open), len(nb_open)))

# ======================================================================== N5 · Quay lại
s = in_window(clean(load("02")))
sess = s[s["su_kien"] == "session_started"].groupby("ma_hv").size()
ev = pd.concat([in_window(clean(load(k)))[["ma_hv", "_t"]] for k in DECISIONS["active_sources"]]).dropna()
ev["_date"] = ev["_t"].dt.normalize()
days = ev.drop_duplicates(["ma_hv", "_date"]).groupby("ma_hv").size()
add("N5", "A · quay lại = ≥2 phiên (session_started)", pct(int((sess >= 2).sum()), len(sess)),
    "mẫu số = người có ≥1 phiên")
add("N5", "B · quay lại = ≥2 ngày có hoạt động (CHỌN để đếm 'quay lại')",
    pct(int((days >= 2).sum()), len(days)), "mẫu số = người hoạt động")
j = pd.concat([sess.rename("s"), days.rename("d")], axis=1).fillna(0)
add("N5", "Người chỉ 1 phiên nhưng hoạt động ≥2 ngày", int(((j.s == 1) & (j.d >= 2)).sum()),
    "để tab mở qua nhiều ngày → đếm phiên đánh giá thấp")
add("N5", "Người ≥2 phiên nhưng chỉ 1 ngày", int(((j.s >= 2) & (j.d == 1)).sum()),
    "đăng nhập lại trong cùng buổi → đếm phiên đánh giá cao")

LAST = pd.Timestamp("2026-11-30")
LAST_FULL = {"W": pd.Timestamp("2026-11-29 23:59:59"), "D": LAST + pd.Timedelta(hours=23, minutes=59)}  # tuần T2–CN trọn vẹn cuối


def retention(cad: str, k: int, eligible_only: bool):
    e = ev[ev["_t"] <= LAST_FULL[cad]].copy()
    e["ky"] = e["_t"].dt.to_period(cad)
    ky0 = e.groupby("ma_hv")["ky"].min()
    last_ky = LAST_FULL[cad].to_period(cad)
    coh = ky0 if not eligible_only else ky0[ky0 <= last_ky - k]
    hit = e[e["ma_hv"].isin(coh.index)].join(ky0.rename("ky0"), on="ma_hv")
    hit = hit[(hit["ky"] - hit["ky0"]).map(lambda x: x.n) == k]["ma_hv"].nunique()
    return hit, len(coh)


for cad, name in (("W", "tuần"), ("D", "ngày")):
    for k in (1, 2):
        h, c = retention(cad, k, eligible_only=True)
        tag = " (CHỌN)" if (cad == "W" and k == 1) else ""
        add("N5", f"Retention {name} {k} · chỉ cohort đủ thời gian quan sát{tag}", pct(h, c))
    h, c = retention(cad, 1, eligible_only=False)
    add("N5", f"Retention {name} 1 · mẫu số gồm cả người vào sau cùng (SAI)", pct(h, c),
        "người vào tuần cuối không thể có kỳ 1")

# ======================================================================== Bộ metric (cho bảng metric + thẻ KPI)
print("\n===== METRIC =====")
metric("tai_khoan_sau_loc", acc_clean)
metric("nguoi_hoat_dong_cua_so_chung", len(a_win))
metric("pct_tai_khoan_co_hoat_dong", pct(len(a_win), acc_clean))

# Activation: mốc = dấu vết tự làm đầu tiên; activation = xem hết ≥1 video trong 7 ngày
first = ev.groupby("ma_hv")["_t"].min()
done_t = vp[vp["xem_het"]].groupby("ma_hv")["_t"].min()
elig = first[first <= LAST - pd.Timedelta(days=7)]
act7 = ((done_t.reindex(elig.index) - elig) <= pd.Timedelta(days=7)).sum()
metric("activation_7d", pct(int(act7), len(elig)),
       "mốc = dấu vết đầu tiên; xem hết ≥1 video (luật C) trong 7 ngày; cohort bắt đầu ≤ 23/11")

# Engagement: số ngày hoạt động / người / tuần hoạt động
pw = ev.assign(w=ev["_t"].dt.to_period("W")).drop_duplicates(["ma_hv", "_date"]).groupby(["ma_hv", "w"]).size()
metric("ngay_hoat_dong_moi_tuan_trung_vi", float(pw.median()), f"trung bình {pw.mean():.2f}")

# Video
metric("pct_cap_xem_het", pct(int(vp["xem_het"].sum()), len(vp)), "mẫu số = cặp người×video đã mở (cửa sổ chung)")
vids_per = vp.groupby("ma_hv")["xem_het"].sum()
metric("video_xem_het_tb_moi_nguoi_mo_video", round(vids_per.mean(), 2), f"trung vị {vids_per.median()}")

# Trợ giảng AI
call = in_window(chat_with_flags())
metric("pct_hoat_dong_dung_AI_tu_viet", pct(len(set(cs_win["ma_hv"]) & a_win), len(a_win)),
       "tin tự viết: bỏ tin bấm nút VÀ tin chép nguyên câu gợi ý slide")
metric("pct_hoat_dong_dung_AI_bo_nut_giu_tin_chep",
       pct(len(set(call.loc[~call["is_button"], "ma_hv"]) & a_win), len(a_win)), "chỉ bỏ tin bấm nút")
metric("pct_hoat_dong_dung_AI_ke_ca_bam_nut", pct(len(set(call["ma_hv"]) & a_win), len(a_win)))
metric("pct_tin_bam_nut", pct(int(call["is_button"].sum()), len(call)))
metric("pct_tin_chep_cau_goi_y", pct(int(call["is_copy"].sum()), len(call)))
metric("pct_tin_tu_viet", pct(int((~call["is_passive"]).sum()), len(call)))
metric("pct_hoat_dong_tra_loi_ban_hoc_AI",
       pct(len(set(call.loc[call["kieu"] == "reply", "ma_hv"]) & a_win), len(a_win)))

# Chỉ số canh chừng: tỷ lệ "hỏi lại / chưa hiểu" trong 10 phút sau một tin tự viết
REASK = re.compile(r"(chưa hiểu|không hiểu|ko hiểu|k hiểu|vẫn chưa|giải thích lại|cách khác|ví dụ khác|dễ hiểu hơn|đơn giản hơn)", re.I)
c2 = cs_win.sort_values(["ma_hv", "_t"]).copy()
c2["next_txt"] = c2.groupby("ma_hv")["cau_hoc_vien_viet"].shift(-1)
c2["next_gap"] = c2.groupby("ma_hv")["_t"].shift(-1) - c2["_t"]
c2["reask"] = c2["next_txt"].astype(str).str.contains(REASK) & (c2["next_gap"] <= pd.Timedelta(minutes=10))
metric("pct_tin_bi_hoi_lai_chua_hieu_10p", pct(int(c2["reask"].sum()), len(c2)),
       "tin tự viết mà tin kế tiếp (≤10 phút) nói chưa hiểu/xin giải thích lại")
lat = pd.to_numeric(call["do_tre_ms"], errors="coerce").dropna() / 1000
metric("do_tre_AI_trung_vi_giay", round(lat.median(), 1), f"p90 = {lat.quantile(.9):.1f}s")

# Sổ hiểu bài
w = clean(load("07"))
w_v = w[w["che_do"] == "viet"]
nl = pd.to_numeric(w_v["so_lan_nho_nhan_xet"], errors="coerce").fillna(0)
metric("pct_y_viet_lai_sau_nhan_xet", pct(int((nl >= 2).sum()), int((nl >= 1).sum())),
       "ý (chế độ viết) có ≥2 lần nhờ nhận xét / ý có ≥1 lần nhận xét → outcome gần nhất có được")
metric("nguoi_viet_lai_sau_nhan_xet", int(w_v.loc[nl >= 2, "ma_hv"].nunique()), f"trên {w_v['ma_hv'].nunique()} người viết")

# North Star: người học "học chủ động" mỗi tuần = trong tuần có ≥1 video xem hết VÀ ≥1 hành động
# chủ động (tin tự viết cho AI, hoặc viết ý trong Sổ hiểu bài)
vw = vp[vp["xem_het"]].assign(w=lambda d: d["_t"].dt.to_period("W"))[["ma_hv", "w"]]
aw = pd.concat([cs_win[["ma_hv", "_t"]], in_window(w)[["ma_hv", "_t"]]]).assign(w=lambda d: d["_t"].dt.to_period("W"))[["ma_hv", "w"]]
ns = vw.drop_duplicates().merge(aw.drop_duplicates(), on=["ma_hv", "w"])
wk_active = ev.assign(w=ev["_t"].dt.to_period("W")).drop_duplicates(["ma_hv", "w"]).groupby("w").size()
ns_w = ns.groupby("w").size().reindex(wk_active.index, fill_value=0)
nsdf = pd.DataFrame({"tuan": wk_active.index.astype(str), "nguoi_hoat_dong": wk_active.values,
                     "nguoi_hoc_chu_dong": ns_w.values})
nsdf = nsdf[(nsdf["tuan"] >= "2026-11-02") & (nsdf["tuan"] < "2026-11-30")]  # chỉ tuần trọn vẹn
print(nsdf.to_string(index=False))
save(nsdf, "north_star_weekly.csv")
metric("north_star_tuan_23_29_11", f"{int(nsdf.iloc[-1].nguoi_hoc_chu_dong)}/{int(nsdf.iloc[-1].nguoi_hoat_dong)}",
       "người học chủ động / người hoạt động trong tuần")

save(pd.DataFrame(rows), "forks.csv")
save(pd.DataFrame(metrics), "metrics.csv")
