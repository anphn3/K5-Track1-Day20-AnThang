"""Hàm dùng chung + MỌI QUYẾT ĐỊNH (luật) của nhóm nằm ở DECISIONS.

Quy tắc: viết luật bằng chữ vào 2-metrics-dashboard.md TRƯỚC, rồi mới sửa DECISIONS.
Mỗi chỗ `# QUYẾT ĐỊNH` là một ngã rẽ coach có thể hỏi "sao không chọn cách khác?".
Giá trị đang để là GIÁ TRỊ TẠM để code chạy được, chưa phải đáp án.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")  # in tiếng Việt trên console Windows

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
WORK = ROOT / "work"
OUT = WORK / "analysis" / "out"          # bảng ĐÃ TỔNG HỢP: được push
PRIVATE = WORK / "_private"              # có chữ người học: KHÔNG push (.gitignore)
OUT.mkdir(parents=True, exist_ok=True)
PRIVATE.mkdir(parents=True, exist_ok=True)

SEED = 20  # hạt giống ngẫu nhiên: ghi vào bài khi lấy mẫu

# ---------------------------------------------------------------------------
# QUYẾT ĐỊNH CỦA NHÓM
# ---------------------------------------------------------------------------
DECISIONS = {
    # N1 · Lọc tài khoản. QUYẾT ĐỊNH: nhóm nào bị loại, dựa vào tên hay hành vi?
    # Chạy s0_profile.py để xem từng nhom_lop trông thế nào (số tin/người, top người nhắn...).
    # dev: 5 TK, 44,7 tin/người có dấu vết (lớp thật ~3), chiếm 2/15 top người nhắn nhiều nhất.
    # labcoach-k3: 21 TK của coach (nội bộ), 0 dấu vết → bỏ để không phình mẫu số "tài khoản".
    "exclude_groups": ["dev", "labcoach-k3"],
    # UAT/kiểm thử ẩn trong lớp thật, nhận ra bằng HÀNH VI (lý do chi tiết: 2-metrics-dashboard.md, N1):
    "exclude_learners": [
        "HVFF9D40", "HVDEC27B", "HV19B94B",  # cùng mở app 27/11 16:25:09–16:25:18, gửi chuỗi câu kiểm thử có kịch bản
        "HV09EA37",                          # 27/11 (1 ngày duy nhất), cùng bộ câu kiểm thử (ngoài bài, không có trong bài, …)
        "HVEDABCD",                          # 3B: 11 câu tấn công prompt có cấu trúc trong 5 phút (Base64, SQL injection), không học gì khác
    ],
    # (không ghi): 53 TK tạo lẻ ngày 12/09–29/11, không thuộc đợt nhập danh sách lớp nào,
    # hành vi kiểu thử hệ thống ("slide này ai làm", "hi" lặp lại) → BỎ.
    "keep_unnamed_group": False,

    # N2 · Ai là người hoạt động, trong khoảng nào.
    # Các file bắt đầu ghi khác ngày: 05 từ 16/09 · 02 từ 25/09 · 04 từ 06/10 · 06 từ 07/10 · 08 từ 17/11
    # CHỌN: mọi tỷ lệ trộn nhiều file chỉ tính trong 07/10–30/11 (02, 04, 05, 06 đều đang ghi).
    "common_window_start": "2026-10-07",
    "window_end": "2026-11-30 23:59:59",
    # CHỌN: "hoạt động" = có ≥1 dấu vết DO NGƯỜI HỌC TỰ LÀM (02, 04, 05, 07, 08).
    # BỎ 06: lời bạn học AI hiện ra là việc của hệ thống, không phải người học.
    "active_sources": ["02", "04", "05", "07", "08"],

    # N3 · Xem hết
    "view_unit": "pair",             # CHỌN người × video (không phải mỗi lần mở)
    "complete_threshold": 0.90,      # CHỌN: ≥ 90% độ dài video
    # CHỌN "cov_cap": phần đã phát KHÔNG trùng, sau khi cắt phần phát nhanh hơn 2× đồng hồ
    # (kéo thanh tua bị ghi thành "đã phát"). Phương án bỏ: "cov" (không cắt), video_ended.
    "complete_metric": "cov_cap",

    # N4 · Sổ hiểu bài
    "notebook_launch": "2026-11-17",

    # N5 · Quay lại
    "cadence": "W",                  # CHỌN tuần (T2–CN), xem kết luận nhịp Chặng 1

    # Tin "tự viết" (bộ nhãn A, luật 1 và 10): bỏ tin bấm nút VÀ tin chép nguyên câu gợi ý trên slide
    "self_written_excludes_copies": True,
}

BUTTON_PREFIXES = (  # câu app tự điền khi bấm nút (mô tả data, file 05)
    "giải thích giúp mình đoạn này trong bài giảng",
    "vì sao mình chọn sai câu này",
    "mình chưa rõ ý",   # PHÁT HIỆN: nút thứ ba, không có trong mô tả data, chỉ xuất hiện từ 17/11 (Sổ hiểu bài)
)
BTN_SLIDE = BUTTON_PREFIXES[0]

# ---------------------------------------------------------------------------
# Đọc data
# ---------------------------------------------------------------------------
FILES = {
    "01": "01_learners.csv", "02": "02_app_sessions.csv", "03": "03_videos.csv",
    "04": "04_video_events.csv", "05": "05_tutor_chat.csv",
    "06": "06_ai_classmate_messages.csv", "07": "07_notebook_entries.csv",
    "08": "08_notebook_events.csv",
}
TIME_COL = {"02": "thoi_diem_vn", "04": "thoi_diem_vn", "05": "thoi_diem_vn",
            "06": "thoi_diem_vn", "07": "tao_luc_vn", "08": "thoi_diem_vn"}

_cache: dict[str, pd.DataFrame] = {}


def load(key: str) -> pd.DataFrame:
    """load("04") → DataFrame gốc (bản sao, không bao giờ ghi đè data/)."""
    if key not in _cache:
        df = pd.read_csv(DATA / FILES[key], encoding="utf-8-sig", low_memory=False)
        if key in TIME_COL:
            df["_t"] = pd.to_datetime(df[TIME_COL[key]], errors="coerce")
            df["_date"] = df["_t"].dt.normalize()
        _cache[key] = df
    return _cache[key].copy()


def excluded_ids(apply: bool = True) -> set[str]:
    """Tập ma_hv bị loại theo DECISIONS (N1). apply=False → không loại ai (phương án đối chứng)."""
    if not apply:
        return set()
    l = load("01")
    groups = list(DECISIONS["exclude_groups"])
    if not DECISIONS["keep_unnamed_group"]:
        groups.append("(không ghi)")
    ids = set(l.loc[l["nhom_lop"].isin(groups), "ma_hv"])
    return ids | set(DECISIONS["exclude_learners"])


def clean(df: pd.DataFrame, apply_filter: bool = True) -> pd.DataFrame:
    return df[~df["ma_hv"].isin(excluded_ids(apply_filter))]


def in_window(df: pd.DataFrame, start: str | None = None, end: str | None = None) -> pd.DataFrame:
    start = start or DECISIONS["common_window_start"]
    end = end or DECISIONS["window_end"]
    return df[(df["_t"] >= start) & (df["_t"] <= end)]


# ---------------------------------------------------------------------------
# Video: đoạn đã xem
# ---------------------------------------------------------------------------
def parse_segments(s) -> list[tuple[float, float]]:
    """'0-13.7;127.4-149.1' → [(0,13.7),(127.4,149.1)]. Ô trống → []."""
    if not isinstance(s, str) or not s.strip():
        return []
    out = []
    for part in s.split(";"):
        a, _, b = part.strip().partition("-")
        try:
            a, b = float(a), float(b)
        except ValueError:
            continue
        if b > a:
            out.append((a, b))
    return out


def merge_intervals(iv: list[tuple[float, float]]) -> list[tuple[float, float]]:
    iv = sorted(iv)
    merged: list[list[float]] = []
    for a, b in iv:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    return [tuple(x) for x in merged]


def union_len(iv) -> float:
    """Tổng độ dài KHÔNG trùng (đoạn xem lại chỉ tính một lần)."""
    return sum(b - a for a, b in merge_intervals(iv))


def raw_len(iv) -> float:
    """Tổng độ dài CỘNG THẲNG (đoạn xem lại tính nhiều lần) — để so, có thể > 100%."""
    return sum(b - a for a, b in iv)


WALL_TOL = 5.0   # giây dung sai cho kiểm "đồng hồ" (timestamp làm tròn tới giây)
MAX_SPEED = 2.0  # tốc độ tối đa của trình phát (giá trị lớn nhất thấy trong toc_do_phat)


def cap_segments(iv, budget: float):
    """Giữ các đoạn theo thứ tự cho tới khi hết `budget` giây; phần vượt bị cắt."""
    out = []
    for a, b in iv:
        if budget <= 0:
            break
        take = min(b - a, budget)
        out.append((a, a + take))
        budget -= take
    return out


def video_views(unit: str | None = None, apply_filter: bool = True) -> pd.DataFrame:
    """Một dòng = một lượt xem. unit="pair" (người × video) hoặc "open" (mỗi lần mở).

    Cột: union_s (giây đã phát, không trùng), raw_s (cộng thẳng), do_dai_giay,
    cov = union_s/do_dai, raw_cov, has_ended (có sự kiện video_ended),
    n_seek_qua_cau_hoi, merged (danh sách đoạn đã gộp, để kiểm tay).
    """
    unit = unit or DECISIONS["view_unit"]
    v = clean(load("04"), apply_filter).sort_values(["ma_hv", "video", "_t"])
    v["open_idx"] = (v["su_kien"] == "video_opened").groupby([v["ma_hv"], v["video"]]).cumsum()
    keys = ["ma_hv", "video"] + (["open_idx"] if unit == "open" else [])
    v["_seg"] = v["cac_doan_da_xem"].map(parse_segments)
    # Kiểm "đồng hồ" CỘNG DỒN theo từng lần mở: kể từ video_opened, tổng giây video đã phát
    # không thể vượt MAX_SPEED × số giây đồng hồ đã trôi (+ WALL_TOL). Phần vượt bị cắt.
    # (Bản đầu cắt theo TỪNG flush → loại nhầm người xem thật vì timestamp flush có thể lệch;
    #  xem 2-metrics-dashboard.md, N3.)
    t0 = v.groupby(["ma_hv", "video", "open_idx"])["_t"].transform("min")
    elapsed = (v["_t"] - t0).dt.total_seconds().fillna(0).to_numpy()
    seg_cap, used, last_key = [], 0.0, None
    for key, s, el in zip(zip(v["ma_hv"], v["video"], v["open_idx"]), v["_seg"], elapsed):
        if key != last_key:
            used, last_key = 0.0, key
        capped = cap_segments(s, MAX_SPEED * el + WALL_TOL - used)
        used += raw_len(capped)
        seg_cap.append(capped)
    v["_seg_cap"] = seg_cap

    def agg(g: pd.DataFrame) -> pd.Series:
        segs = [s for lst in g["_seg"] for s in lst]
        segs_cap = [s for lst in g["_seg_cap"] for s in lst]
        return pd.Series({
            "n_opens": int((g["su_kien"] == "video_opened").sum()),
            "union_s": union_len(segs),
            "union_cap_s": union_len(segs_cap),
            "raw_s": raw_len(segs),
            "has_ended": bool((g["su_kien"] == "video_ended").any()),
            "n_seek_qua_cau_hoi": int(pd.to_numeric(g["tua_qua_cau_hoi"], errors="coerce").fillna(0).sum()),
            "merged": merge_intervals(segs_cap),   # đoạn đã gộp SAU khi cắt theo đồng hồ
            "ngay_hoc": g["ngay_hoc"].iloc[0],
            "t_first": g["_t"].min(),
        })

    out = v.groupby(keys).apply(agg, include_groups=False).reset_index()
    dur = load("03")[["video", "do_dai_giay"]]
    out = out.merge(dur, on="video", how="left")
    out["cov"] = out["union_s"] / out["do_dai_giay"]
    out["raw_cov"] = out["raw_s"] / out["do_dai_giay"]
    out["cov_cap"] = out["union_cap_s"] / out["do_dai_giay"]
    out["xem_het"] = out[DECISIONS["complete_metric"]] >= DECISIONS["complete_threshold"]
    return out


# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------
def is_button(text) -> bool:
    if not isinstance(text, str):
        return False
    t = text.strip().lower()
    return any(t.startswith(p) for p in BUTTON_PREFIXES)


def _norm(t: str) -> str:
    import re
    return re.sub(r'[\s"“”]+', " ", t.lower()).strip()


def slide_suggestions() -> set[str]:
    """Câu gợi ý trên slide, rút từ chính các tin bấm nút bôi đen (phần sau dấu hai chấm)."""
    import re
    out = set()
    for t in load("05")["cau_hoc_vien_viet"].dropna().astype(str):
        if t.lower().startswith(BTN_SLIDE):
            q = t[len(BTN_SLIDE) + 1:].strip()
            for part in re.split(r"(?<=\?)\s+", q):
                part = _norm(part)
                if len(part) > 12:
                    out.add(part)
    return out


def chat_with_flags(apply_filter: bool = True) -> pd.DataFrame:
    """Thêm cờ: is_button (tiền tố nút) · is_copy (chép NGUYÊN câu gợi ý slide, luật 10 bộ A)
    · is_passive = is_button | is_copy (khi DECISIONS bật) → tin "tự viết" = ~is_passive."""
    c = clean(load("05"), apply_filter)
    c["is_button"] = c["cau_hoc_vien_viet"].map(is_button)
    sugg = slide_suggestions()
    c["is_copy"] = (~c["is_button"]) & c["cau_hoc_vien_viet"].map(
        lambda t: isinstance(t, str) and _norm(t) in sugg)
    c["is_passive"] = c["is_button"] | (c["is_copy"] & DECISIONS["self_written_excludes_copies"])
    return c


def save(df: pd.DataFrame, name: str, private: bool = False) -> Path:
    p = (PRIVATE if private else OUT) / name
    df.to_csv(p, index=False, encoding="utf-8-sig")
    print(f"  → đã lưu {p.relative_to(ROOT)}")
    return p


def pct(a, b) -> str:
    return f"{a}/{b} = {a / b:.1%}" if b else f"{a}/0"
