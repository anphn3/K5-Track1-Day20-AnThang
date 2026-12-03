"""Chặng 3 · Bước 6 · Đo độ khớp người–người, model–người, bảng nhầm lẫn.

Cần có (chỉ mã tin + nhãn, không chữ → để ngay trong work/3-labeling/):
  work/3-labeling/hand-labels.csv          (từ s3_prepare.py, sau khi điền phiếu)
  work/3-labeling/model_on_hand_v1.csv     cột: ma_tin,nhan_A[,nhan_B]   (model + prompt v1, cả 30 tin)
  work/3-labeling/model_on_hand_v2.csv     cột: ma_tin,nhan_A            (prompt v2, ít nhất 15 tin nửa sau)
  work/3-labeling/labels.csv               nhãn model trên 300 tin (để xem phân bố)

Chạy: python work/analysis/s3_agreement.py
In ra các bảng markdown → dán vào agreement.md.
Nhớ: sửa prompt dựa trên lỗi ở stt 1–15, ĐO v2 trên stt 16–30.
"""
from pathlib import Path

import pandas as pd

from common import WORK

LAB = WORK / "3-labeling"
LABELS_A = ["coc_loc", "ngoai_bai", "bam_nut", "dap_ngan", "tu_hoi", "hoi_sau", "neu_y_rieng"]


def read(name):
    p = LAB / name
    return pd.read_csv(p, dtype=str).fillna("") if p.exists() else None


def kappa(a: pd.Series, b: pd.Series) -> float:
    po = (a == b).mean()
    cats = set(a) | set(b)
    pe = sum((a == k).mean() * (b == k).mean() for k in cats)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def agree(a, b, label):
    m = (a == b)
    print(f"| {label} | {m.sum()} / {len(m)} | {m.mean():.0%} | κ = {kappa(a, b):.2f} |")


def confusion(truth, pred):
    cm = pd.crosstab(pd.Categorical(truth, LABELS_A), pd.Categorical(pred, LABELS_A), dropna=False)
    print("| chốt \\ model | " + " | ".join(LABELS_A) + " |")
    print("|---" * (len(LABELS_A) + 1) + "|")
    for k in LABELS_A:
        print(f"| {k} | " + " | ".join(str(int(x)) if x else "" for x in cm.loc[k]) + " |")


hand = read("hand-labels.csv")
hand["stt"] = hand["stt"].astype(int)
print("## Độ khớp\n\n| So sánh | Khớp | % | Kappa |\n|---|---|---|---|")
if (hand["nhan_nguoi_1"] != "").all() and (hand["nhan_nguoi_2"] != "").all():
    agree(hand["nhan_nguoi_1"], hand["nhan_nguoi_2"], "Người 1 vs người 2 (trước khi chốt)")
else:
    print("| Người 1 vs người 2 | (chưa điền đủ phiếu) | | |")

for ver in ("v1", "v2"):
    m = read(f"model_on_hand_{ver}.csv")
    if m is None:
        print(f"| Model {ver} | (chưa có model_on_hand_{ver}.csv) | | |")
        continue
    j = hand.merge(m[["ma_tin", "nhan_A"]], on="ma_tin")
    for part, sel in (("cả 30", j), ("stt 1–15 (sửa)", j[j.stt <= 15]), ("stt 16–30 (đo)", j[j.stt > 15])):
        if len(sel):
            agree(sel["nhan_chot"], sel["nhan_A"], f"Model {ver} vs nhãn chốt · {part}")
    if ver == "v1":
        print("\n## Bảng nhầm lẫn (prompt v1): hàng = nhãn chốt, cột = model\n")
        confusion(j["nhan_chot"], j["nhan_A"])
        print("\n## Từng nhãn (recall: trong các tin chốt là X, model gắn đúng bao nhiêu)\n")
        for k in LABELS_A:
            s = j[j["nhan_chot"] == k]
            if len(s):
                print(f"- {k}: {(s['nhan_A'] == k).sum()}/{len(s)}")
        print("\n## Tin model gắn sai (chọn 3, giải thích vì sao)\n")
        print(j.loc[j["nhan_chot"] != j["nhan_A"], ["stt", "ma_tin", "nhan_chot", "nhan_A"]].to_string(index=False))
    print()

lab = read("labels.csv")
if lab is not None and len(lab):
    print("## Phân bố nhãn trên mẫu 300 tin\n")
    for col in [c for c in ("nhan_A", "nhan_B") if c in lab]:
        vc = lab[col].value_counts()
        print(f"**{col}** (n={len(lab)})\n")
        print("\n".join(f"- {k}: {v} ({v / len(lab):.0%})" for k, v in vc.items()), "\n")
