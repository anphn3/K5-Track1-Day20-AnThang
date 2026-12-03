"""Chặng 3 · Chuẩn bị file cho gắn nhãn.

Chạy: python work/analysis/s3_prepare.py
Làm 4 việc:
  1. Chép cột nhãn từ data/hand_label_sheet.csv → work/3-labeling/hand-labels.csv (chỉ mã tin + nhãn)
     (chạy lại sau khi hai người điền xong phiếu)
  2. Mẫu 50 tin để dựng bộ nhãn B           → work/_private/sample50_codebookB.csv
  3. Mẫu 300 tin để chạy model               → work/_private/sample300_for_model.csv
  4. 30 tin phiếu tay ở dạng đưa cho model   → work/_private/hand30_half1.csv / hand30_half2.csv
     + bản text chia lô để dán vào khung chat → work/_private/batches/*.txt

Mọi file trong work/_private/ có chữ người học → đã .gitignore, KHÔNG push.
Mẫu ngẫu nhiên dùng SEED trong common.py → ghi SEED vào codebook-B.md và prompt.md.
"""
import pandas as pd

from common import DATA, PRIVATE, SEED, WORK, chat_with_flags, save

# 1 ----------------------------------------------------------------------------
sheet = pd.read_csv(DATA / "hand_label_sheet.csv", encoding="utf-8-sig", dtype=str).fillna("")
hl = sheet[["stt", "ma_tin", "nhan_nguoi_1", "nhan_nguoi_2", "nhan_chot", "ghi_chu"]]
hl.to_csv(WORK / "3-labeling" / "hand-labels.csv", index=False, encoding="utf-8")
filled = (hl["nhan_nguoi_1"] != "").sum(), (hl["nhan_nguoi_2"] != "").sum(), (hl["nhan_chot"] != "").sum()
print(f"hand-labels.csv: đã điền P1={filled[0]}/30, P2={filled[1]}/30, chốt={filled[2]}/30")
print("  (nhớ: ghi_chu chỉ ghi lý do, không chép chữ người học)")

# Ngữ cảnh cho từng tin ----------------------------------------------------------
def with_context(apply_filter: bool) -> pd.DataFrame:
    c = chat_with_flags(apply_filter).sort_values(["ma_hv", "video", "_t"])
    prev = c.groupby(["ma_hv", "video"])
    c["tin_truoc"] = prev["cau_hoc_vien_viet"].shift(1)
    gap = c["_t"] - prev["_t"].shift(1)
    c.loc[gap > pd.Timedelta(minutes=45), "tin_truoc"] = None  # cùng quy ước với phiếu tay
    return c


c = with_context(True)            # mẫu 50 / 300: ĐÃ lọc tài khoản test, UAT
c_all = with_context(False)       # phiếu 30 tin do lớp chọn sẵn, có 1 tin của TK UAT (T01993) → lấy từ data chưa lọc
ctx_cols = ["ma_tin", "kenh", "kieu", "agent_duoc_goi", "dang_lam_bai",
            "loi_ai_dang_duoc_tra_loi", "tin_truoc", "cau_hoc_vien_viet", "is_button"]

pool = c[~c["ma_tin"].isin(sheet["ma_tin"])]  # không lẫn 30 tin chấm điểm vào mẫu
# 2 ----------------------------------------------------------------------------
save(pool.sample(50, random_state=SEED)[ctx_cols], "sample50_codebookB.csv", private=True)
# 3 ----------------------------------------------------------------------------
s300 = pool.sample(300, random_state=SEED + 1)[ctx_cols]
save(s300, "sample300_for_model.csv", private=True)
# QUYẾT ĐỊNH: có gửi tin is_button cho model không, hay gắn thẳng bam_nut bằng luật? Ghi vào prompt.md

# 4 ----------------------------------------------------------------------------
h = c_all[c_all["ma_tin"].isin(sheet["ma_tin"])].set_index("ma_tin").loc[sheet["ma_tin"]].reset_index()
h.insert(0, "stt", sheet["stt"].astype(int).values)
save(h[h["stt"] <= 15][["stt"] + ctx_cols], "hand30_half1.csv", private=True)   # dùng để SỬA prompt
save(h[h["stt"] > 15][["stt"] + ctx_cols], "hand30_half2.csv", private=True)    # dùng để ĐO lại

# Lô text để dán vào khung chat AI ---------------------------------------------
bdir = PRIVATE / "batches"
bdir.mkdir(exist_ok=True)


def to_text(df: pd.DataFrame) -> str:
    lines = []
    for r in df.itertuples():
        lines.append(f"<tin ma_tin=\"{r.ma_tin}\" kenh=\"{r.kenh}\" kieu=\"{r.kieu}\">")
        if isinstance(r.loi_ai_dang_duoc_tra_loi, str):
            lines.append(f"  <loi_ai_dang_duoc_tra_loi>{r.loi_ai_dang_duoc_tra_loi}</loi_ai_dang_duoc_tra_loi>")
        if isinstance(r.tin_truoc, str):
            lines.append(f"  <tin_truoc_cua_nguoi_hoc>{r.tin_truoc}</tin_truoc_cua_nguoi_hoc>")
        lines.append(f"  <cau_hoc_vien_viet>{r.cau_hoc_vien_viet}</cau_hoc_vien_viet>")
        lines.append("</tin>")
    return "\n".join(lines)


for name, df in [("hand30_half1", h[h["stt"] <= 15]), ("hand30_half2", h[h["stt"] > 15])]:
    (bdir / f"{name}.txt").write_text(to_text(df), encoding="utf-8")
BATCH = 50
for i in range(0, len(s300), BATCH):
    (bdir / f"s300_batch_{i // BATCH + 1:02d}.txt").write_text(to_text(s300.iloc[i:i + BATCH]), encoding="utf-8")
print(f"  → lô text trong {bdir.relative_to(WORK.parent)}")
