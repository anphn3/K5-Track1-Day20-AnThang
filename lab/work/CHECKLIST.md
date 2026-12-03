# Checklist làm bài · Lab ngày 20 (Preclass)

> Hạn nộp: **23:59 thứ Sáu 4/12/2026** · Nộp link repo `K5-Track1-Day20-TênNhóm` trên LMS (mỗi người nộp cùng link).
> Ký hiệu: **P1** = người 1, **P2** = người 2. Ô `[ ]` tick khi xong.

## 0 · Chuẩn bị (10')
- [ ] Repo cặp tạo từ template (Cách 1), Public, đã mời người còn lại làm collaborator
- [ ] Cả hai clone về, cài môi trường: xem `work/analysis/README.md`
- [ ] Điền `work/TEAM.md` (họ tên, GitHub, ai làm phần nào)
- [ ] Chạy `python work/analysis/s0_profile.py` để có cái nhìn đầu tiên về data

## Chặng 1 · Hiểu sản phẩm (30') → `work/1-product.md`
- [ ] P1, P2: mỗi người tự dùng thử 6 bước trên preclass-online.com
- [ ] Chụp ảnh câu hỏi Snoop + câu trả lời → `work/img/snoop-1.png` (+ 1 câu nhận xét)
- [ ] Bản đồ dấu vết ≥ 5 dòng (mỗi bước → file/sự kiện/cột; ghi rõ bước nào **không** có dấu vết)
- [ ] Ít nhất 1 chỗ dấu vết **có thể nói sai** (vd. `video_ended`, `hidden`)
- [ ] Core Action Card: cả sản phẩm + 3 tính năng (ai · làm gì · với cái gì · thế nào là xong)
- [ ] Kết luận nhịp + 1 quan sát từ data → chạy `s1_rhythm.py`, xem `out/rhythm_*.png`
- [ ] **GATE 1**

## Chặng 2 · Đo và dashboard (75') → `work/2-metrics-dashboard.md`
- [ ] Bảng metric 6–8 dòng (activation, engagement, retention, North Star, canh chừng, ≥1 metric/tính năng; ghi output/outcome)
- [ ] Retention đủ 6 thành phần · 3 giả thuyết
- [ ] **Viết luật bằng chữ trước**, rồi mới sửa `DECISIONS` trong `work/analysis/common.py`
- [ ] Lọc tài khoản (N1): lọc gì, dựa vào đâu, số đổi bao nhiêu → `s0_profile.py` + `s2_forks.py`
- [ ] 5 ngã rẽ, mỗi ngã rẽ có số **cả hai** phương án → `s2_forks.py` → `out/forks.csv`
- [ ] Kiểm tay 10 cặp người × video → `s2_handcheck.py` → điền khớp …/10
- [ ] Hỏi AI 2 câu (% xem hết, % dùng trợ giảng AI), **dán nguyên** câu trả lời, đối chiếu
- [ ] Bảng phần B → `s2_feature_tables.py`
- [ ] Điền 6 thẻ KPI vào `work/dashboard/kpi.csv` (có định nghĩa + mẫu số + so với gì, ≥1 thẻ outcome)
- [ ] Dựng dashboard → `dashboard.py` → `work/dashboard/dashboard.png`
- [ ] 3 insight (điều thấy có số · vì sao · làm gì tiếp), ≥1 insight kiểm giả thuyết
- [ ] **GATE 2**

## Chặng 3 · Gắn nhãn (45') → `work/3-labeling/`
- [ ] P1 điền `nhan_nguoi_1`, P2 điền `nhan_nguoi_2` trên `data/hand_label_sheet.csv` — **riêng, không AI, không nhìn bài nhau**
- [ ] So khớp người–người, bàn & chốt `nhan_chot` + `ghi_chu`
- [ ] `s3_prepare.py` → copy nhãn sang `hand-labels.csv` + tạo mẫu 50 tin (bộ nhãn B) và 300 tin (chạy model) trong `work/_private/`
- [ ] Bộ nhãn B 5–8 nhãn (định nghĩa, 2 ví dụ mã tin, 1 ca dễ nhầm), "khác" < 10% → `codebook-B.md`
- [ ] Prompt v1 (đủ định nghĩa, luật phân xử, ngữ cảnh, định dạng ra, câu chống tiêm lệnh) → `prompt.md`
- [ ] Model gắn 30 tin phiếu tay → `work/_private/model_on_hand_v1.csv`
- [ ] Sửa prompt dựa trên **15 tin đầu**, đo lại trên **15 tin sau** (v2) → `s3_agreement.py`
- [ ] Model gắn 300 tin → `labels.csv` (chỉ `ma_tin` + nhãn)
- [ ] `agreement.md`: số khớp, bảng nhầm lẫn, 3 tin sai + lý do, phân bố nhãn
- [ ] **GATE 3**

## Chặng 4 · Phân nhóm, pro user, trả lời sếp (30') → `work/4-segments.md`
- [ ] Đặt ngưỡng chia nhóm trong `s4_segments.py` → số người mỗi nhóm, bảng so 3 tính năng
- [ ] Kiểm vòng lặp: chỉ số dùng để chia nhóm **không** dùng để kết luận nhóm khác nhau
- [ ] Chọn 4 pro user, kiểm `nhom_lop` (không phải test/UAT) → log riêng trong `work/_private/pro_users/`
- [ ] P1 đọc 2, P2 đọc 2: gắn nhãn A mọi tin, chấm 5 câu trả lời AI/người, chân dung hành vi
- [ ] 2 insight (mỗi insight ≥2 mã tin từ ≥2 người), so với số đông, 1 đề xuất, 1 sự kiện còn thiếu
- [ ] Thêm phần C vào dashboard (chạy lại `dashboard.py`)
- [ ] **Trả lời sếp**: kết luận · 3 con số (định nghĩa + mẫu số) · 1 đề xuất · 1 tracking còn thiếu
- [ ] **GATE 4**

## Trước khi push (tự soi)
- [ ] `git status`: không có file nào trong `data/` bị đổi (trừ phiếu 30 tin), không có `work/_private/`
- [ ] Không file nào chép chữ dài của người học (trích < 20 chữ, dẫn mã tin)
- [ ] Mỗi tỷ lệ trên dashboard ghi mẫu số; tử & mẫu cùng nhóm người, cùng khoảng thời gian
- [ ] Luật "xem hết" đã kiểm tay; không cộng trùng đoạn xem lại
- [ ] Tin bấm nút đã tách khỏi tin tự viết
- [ ] `AI_SUPPORT_LOG.md` có đủ 4 chặng (AI làm gì · sai ở đâu · nhóm sửa gì)
- [ ] Cả hai người tập trả lời: "số này từ file nào, luật nào, cách khác ra bao nhiêu?"
