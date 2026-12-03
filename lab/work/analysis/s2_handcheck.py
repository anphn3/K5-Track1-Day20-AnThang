"""Chặng 2 · Bước 4 · Kiểm tay luật "xem hết" trên 10 cặp người × video ngẫu nhiên.

Chạy: python work/analysis/s2_handcheck.py [--tricky]
  --tricky : lấy 10 cặp CÓ video_ended nhưng phát chưa tới ngưỡng (ca dễ nói sai)
  --seed N : đổi hạt giống (mẫu XÁC NHẬN mới sau khi đã sửa luật dựa trên mẫu đầu)
Ra:   in ra dấu vết từng cặp + out/handcheck_template.csv để nhóm điền cột ket_luan_tay.

Cách làm: ĐỌC dấu vết, TỰ kết luận "xem hết / không" TRƯỚC khi nhìn cột ket_qua_luat.
"""
import sys

from common import DECISIONS, SEED, clean, load, merge_intervals, parse_segments, save, video_views

thr = DECISIONS["complete_threshold"]
seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else SEED
vv = video_views("pair")
vv = vv[vv["do_dai_giay"].notna()]
if "--tricky" in sys.argv:
    sample = vv[vv["has_ended"] & ~vv["xem_het"]].sample(10, random_state=seed)
else:
    sample = vv.sample(10, random_state=seed)

ev = clean(load("04"))
cols = ["_t", "su_kien", "mo_tu_giay", "cac_doan_da_xem", "ly_do_ghi",
        "so_lan_chuyen_tab", "toc_do_phat", "tua_tu_giay", "tua_den_giay", "tua_qua_cau_hoi"]
for i, r in enumerate(sample.itertuples(), 1):
    g = ev[(ev["ma_hv"] == r.ma_hv) & (ev["video"] == r.video)].sort_values("_t")
    print("=" * 100)
    print(f"#{i}  {r.ma_hv} × {r.video}   độ dài {r.do_dai_giay:.0f}s   ({len(g)} dòng)")
    print(g[cols].to_string(index=False, na_rep=""))
    segs = [s for x in g["cac_doan_da_xem"] for s in parse_segments(x)]
    print(f"  đoạn đã gộp: {merge_intervals(segs)}")
    print(f"  LUẬT → cov={r.cov:.0%} · sau cắt đồng hồ cov_cap={r.cov_cap:.0%} (cộng thẳng {r.raw_cov:.0%}) "
          f"· has_ended={r.has_ended} → {'XEM HẾT' if r.xem_het else 'chưa'}")

tpl = sample[["ma_hv", "video", "do_dai_giay", "cov", "cov_cap", "raw_cov", "has_ended"]].copy()
tpl["ket_qua_luat"] = sample["xem_het"].map({True: "xem_het", False: "chua"})
tpl["ket_luan_tay"] = ""      # TODO nhóm điền
tpl["khop"] = ""              # TODO
tpl["ghi_chu"] = ""
save(tpl.round(3), f"handcheck_{'tricky' if '--tricky' in sys.argv else 'random'}_seed{seed}.csv")
