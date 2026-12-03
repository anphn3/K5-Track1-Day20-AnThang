# work/analysis · Khung code phân tích

Code chỉ **chạy luật**. Luật (lọc ai, ngưỡng nào, mẫu số nào) là **quyết định của nhóm**, nằm hết ở
`DECISIONS` trong [`common.py`](common.py). Giá trị đang để là **giá trị tạm** để code chạy được, chưa phải đáp án.

## Cài đặt (một lần)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r work/analysis/requirements.txt
```

Chạy mọi script từ thư mục gốc repo, ví dụ `python work/analysis/s2_forks.py`.

## Thứ tự chạy

| Script | Chặng | Làm gì | Ra file |
|---|---|---|---|
| `s0_profile.py` | 2 · N1 | Soi từng `nhom_lop`, top người nhắn, khoảng thời gian từng file | `out/s0_groups.csv` |
| `s1_rhythm.py` | 1 · nhịp | Người hoạt động theo ngày, thứ×giờ, ngày học N được xem khi nào | `out/rhythm_*.png/csv` |
| `s2_forks.py` | 2 · N1–N5 | **5 ngã rẽ, mỗi ngã rẽ tính theo 2+ phương án** | `out/forks.csv`, `out/video_views_pair.csv` |
| `s2_handcheck.py` | 2 · kiểm tay | In dấu vết 10 cặp người×video ngẫu nhiên (`--tricky`: 10 ca có `video_ended` mà phát chưa đủ) | `out/handcheck_template.csv` |
| `s2_feature_tables.py` | 2 · phần B | Bảng bỏ dở video, vị trí hỏi AI, Sổ hiểu bài theo ngày | `out/video_dropoff.csv`, `out/chat_positions.csv`, `out/notebook_daily.csv` |
| `s3_prepare.py` | 3 | Chép nhãn tay → `hand-labels.csv`; mẫu 50 / 300 tin; 30 tin phiếu chia 2 nửa; lô text để dán vào chat AI | `work/_private/…` |
| `s3_agreement.py` | 3 · độ khớp | Khớp người–người, model–người (v1, v2, theo nửa), kappa, bảng nhầm lẫn, phân bố nhãn | in ra markdown |
| `s4_segments.py` | 4 | Đặc trưng mỗi người, chia nhóm (ngưỡng ở biến `T`), ứng viên pro user. `s4_segments.py HV… HV… HV… HV…` xuất log 4 pro user | `out/learner_features.csv`, `out/segments_summary.csv` |
| `dashboard.py` | 2, 4 | Ghép phần A (`work/dashboard/kpi.csv`), B, C thành một ảnh | `work/dashboard/dashboard.png` |

## Chỗ phải tự quyết (tìm `QUYẾT ĐỊNH` / `TODO` trong code)

- `common.py → DECISIONS`: nhóm bị loại (N1), khoảng thời gian chung và file nào tính "hoạt động" (N2),
  đơn vị lượt xem + ngưỡng xem hết (N3), nhịp đo (N5).
- `s2_feature_tables.py`: thẻ "dùng trợ giảng AI" có tính tin bấm nút / tin trả lời không.
- `s3_prepare.py`: có gửi tin bấm nút cho model hay gắn `bam_nut` bằng luật.
- `s4_segments.py → T`: ngưỡng chia nhóm. Nhớ lỗi vòng lặp: chỉ số dùng để chia thì không dùng để kết luận.
- `work/dashboard/kpi.csv`: 6 thẻ KPI (số, định nghĩa, mẫu số, so với gì, output/outcome).

Đổi một quyết định → chạy lại script → **ghi số cũ và số mới vào bảng ngã rẽ**. Đó chính là phần được chấm.

## Riêng tư

- `out/` chỉ chứa bảng đã tổng hợp hoặc mã giả + số đếm: được push.
- `work/_private/` chứa chữ người học (mẫu để gắn nhãn, log pro user): **đã .gitignore, không push**.
- Không sửa gì trong `data/` (trừ 3 cột nhãn trên `hand_label_sheet.csv`).
- Nhờ AI đọc file trong `_private/` thì dùng công cụ không lấy data để huấn luyện, và ghi vào `AI_SUPPORT_LOG.md`.
