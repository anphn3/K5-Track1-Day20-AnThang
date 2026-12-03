"""Bước 0 · Soi data trước khi quyết định lọc (N1) và khoảng thời gian (N2).

Chạy: python work/analysis/s0_profile.py
Đọc output, rồi điền DECISIONS["exclude_groups"] trong common.py + ghi lý do vào bài.
"""
import pandas as pd

from common import FILES, TIME_COL, load, save

print("=== Khoảng thời gian thật của từng file ===")
for k in TIME_COL:
    df = load(k)
    print(f"  {FILES[k]:32s} {df['_t'].min()}  →  {df['_t'].max()}   ({len(df):,} dòng)")

l = load("01")
counts = {}
for k in ["02", "04", "05", "06", "07", "08"]:
    counts[k] = load(k).groupby("ma_hv").size()
act = pd.DataFrame(counts).fillna(0).astype(int)
act.columns = [f"dong_{k}" for k in act.columns]
p = l.merge(act, left_on="ma_hv", right_index=True, how="left").fillna(
    {c: 0 for c in act.columns})
self_src = ["dong_02", "dong_04", "dong_05", "dong_07", "dong_08"]
p["co_dau_vet"] = p[self_src].sum(axis=1) > 0

print("\n=== Theo nhom_lop: trông có giống một lớp học không? ===")
g = p.groupby("nhom_lop").agg(
    so_tk=("ma_hv", "size"),
    co_dau_vet=("co_dau_vet", "sum"),
    khoa=("khoa", lambda s: ",".join(sorted(s.dropna().unique())) or "-"),
    ngay_tao=("ngay_tao_tai_khoan", lambda s: f"{s.min()}..{s.max()}"),
    tin_chat=("dong_05", "sum"),
    phien_app=("dong_02", "sum"),
    dau_vet_video=("dong_04", "sum"),
)
g["tin_chat_moi_nguoi_co_dau_vet"] = (g["tin_chat"] / g["co_dau_vet"].clip(lower=1)).round(1)
g["ty_le_co_dau_vet"] = (g["co_dau_vet"] / g["so_tk"]).round(2)
print(g.sort_values("so_tk", ascending=False).to_string())
save(g.reset_index(), "s0_groups.csv")

print("\n=== 15 tài khoản nhắn AI nhiều nhất (ai là 'người dùng tích cực nhất'?) ===")
top = p.sort_values("dong_05", ascending=False).head(15)
print(top[["ma_hv", "nhom_lop", "khoa", "dong_05", "dong_02", "dong_04", "dong_07"]].to_string(index=False))

print("\n=== Tài khoản không có dấu vết nào (tự làm) ===")
print(f"  {(~p['co_dau_vet']).sum()} / {len(p)} tài khoản")

print("\nGỢI Ý TỰ HỎI: nhóm nào ngày tạo/khoá/hành vi khác hẳn lớp học? "
      "Có ai nhắn rất nhiều kiểu thử hệ thống? (đọc vài tin của họ trong 05, ĐỪNG chép vào bài)")
