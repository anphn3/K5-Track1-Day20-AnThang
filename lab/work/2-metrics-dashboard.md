# Chặng 2 · Đo và dựng dashboard

Mọi số dưới đây tính bằng `work/analysis/s2_forks.py`, theo luật trong `DECISIONS` ở `work/analysis/common.py`. Phạm vi: **cửa sổ chung 07/10–30/11/2026** (ngày mà mọi file đều đã ghi), sau khi lọc tài khoản theo N1. Bảng số đầy đủ nằm ở `analysis/out/forks.csv` và `analysis/out/metrics.csv`.

## Bộ metric (Bước 1)

| # | Metric | Định nghĩa | Tính từ file và cột nào | Output hay outcome | Vì sao chọn |
|---|---|---|---|---|---|
| 1 | **Người học chủ động / tuần** (North Star) | Người hoạt động trong tuần có xem hết ≥1 video **và** (≥1 tin tự viết cho AI **hoặc** ≥1 ý trong sổ) / người hoạt động trong tuần. Tuần 23–29/11: **20/241 = 8.3%** | 04 (`cac_doan_da_xem`), 05 (`cau_hoc_vien_viet`, cờ tin bấm nút/chép), 07 (`ma_hv`, `tao_luc_vn`) | outcome (gần) | Gộp đúng core action ở Chặng 1: vừa tiếp nhận vừa xử lý lại kiến thức. Đo theo tuần vì nhịp là tuần. |
| 2 | **Ý được viết lại sau nhận xét** | Ý có ≥2 lần nhờ Snoop nhận xét / ý có ≥1 lần nhận xét: **29/83 = 34.9%** (12 trên 20 người viết) | 07 `so_lan_nho_nhan_xet`, 08 `so_hieu_bai_reviewed` + `lan_nho_nhan_xet` | **outcome** | Người học tự sửa cách hiểu sau phản hồi. Đây là dấu vết gần "hiểu bài" nhất mà data có. |
| 3 | % cặp người×video được xem hết | Cặp đã phát ≥90% độ dài (hợp đoạn, chặn phần phát nhanh hơn 2× thời gian thực) / cặp đã mở: **1981/4909 = 40.4%** | 04 `video_segments_flushed.cac_doan_da_xem`, `video_opened`; 03 `do_dai_giay` | output | Video là kênh tiếp nhận chính; phải đo bằng thời lượng thật sự phát, không bằng `video_ended` (xem N3). |
| 4 | Kích hoạt 7 ngày | Xem hết ≥1 video trong 7 ngày kể từ dấu vết đầu tiên: **162/530 = 30.6%** | 02, 04, 05, 07, 08 (dấu vết đầu tiên); 04 (xem hết) | output | Cho biết người mới có tới được giá trị đầu tiên không. |
| 5 | Quay lại tuần kế tiếp | Có hoạt động ở tuần ngay sau tuần đầu tiên: **227/530 = 42.8%** | 02, 04, 05, 07, 08 `thoi_diem_vn` | output | Đo theo tuần vì nhịp là tuần (Chặng 1). |
| 6 | % người hoạt động có tự viết cho AI | ≥1 tin tự gõ (bỏ tin bấm nút và tin chép nguyên câu gợi ý slide) / người hoạt động: **160/584 = 27.4%** | 05 `cau_hoc_vien_viet` | output | Tách "bấm nút" khỏi "tự hỏi". Tính cả nút thì thành 34.4%, nghĩa là một phần năm "người dùng AI" chỉ bấm nút. |
| 7 | Tỷ lệ bị hỏi lại "chưa hiểu" (canh chừng) | Tin tự viết mà tin kế tiếp trong 10 phút nói "chưa hiểu / giải thích lại": **13/906 = 1.4%** | 05 `cau_hoc_vien_viet`, `thoi_diem_vn` | output (canh chừng) | Nếu AI giải thích tệ đi thì tỷ lệ này tăng. |
| 8 | Độ trễ trả lời của AI (canh chừng) | Trung vị **2.4 giây**, p90 **4.7 giây** | 05 `do_tre_ms` | output (canh chừng) | Chậm quá thì người học bỏ hỏi. |

**Activation:** sự kiện bắt đầu = dấu vết tự làm đầu tiên trong cửa sổ chung (phiên app, mở video, gửi tin, mở sổ) · sự kiện activation = **xem hết ≥1 video** theo luật N3 · khung thời gian = **7 ngày**. Chỉ tính cohort bắt đầu từ 07/10 đến 23/11 để ai cũng có đủ 7 ngày quan sát → **162/530 = 30.6%**.

**Retention (6 thành phần):**
1. **Ai:** người hoạt động trong cửa sổ chung, sau lọc N1 (584 người).
2. **Mốc bắt đầu:** tuần (thứ Hai–Chủ nhật) có dấu vết tự làm đầu tiên.
3. **Hành vi tính là quay lại:** có **bất kỳ** dấu vết tự làm nào (phiên app 02, sự kiện video 04, tin gửi AI 05, ý trong sổ 07, sự kiện sổ 08). Không tính 06, vì đó là AI nói chứ không phải người học làm. Không dùng "≥2 phiên", vì phiên đếm sai cả hai chiều (N5).
4. **Nhịp:** tuần.
5. **Kỳ đo:** tuần 1 và tuần 2 sau tuần bắt đầu. Chỉ dùng tuần đủ 7 ngày; tuần cuối cùng có trong data là 23–29/11, còn 30/11 bị bỏ vì là tuần dở.
6. **Mẫu số:** chỉ những người mà tuần kỳ đo nằm trọn trong data (tuần 1: 530 người, tuần 2: 506 người). Người vào ở tuần cuối không thể có tuần kế tiếp, nên đưa họ vào mẫu số sẽ kéo tỷ lệ xuống sai (39.0% thay vì 42.8%).

Kết quả: tuần 1 **227/530 = 42.8%**, tuần 2 **173/506 = 34.2%**.

**North Star:** người học chủ động / tuần (metric 1) · **Chỉ báo sớm:** kích hoạt 7 ngày (metric 4) và % người hoạt động có tự viết cho AI (metric 6) · **Chỉ số canh chừng:** tỷ lệ bị hỏi lại "chưa hiểu" (metric 7), độ trễ AI (metric 8), và tỷ lệ câu trả lời của AI có câu rào "ngoài bài giảng / ngoài phạm vi" (xem insight 2).

## Ba giả thuyết
1. Người học **tự viết** cho trợ giảng AI thì **xem hết video nhiều hơn**, vì người tự đặt câu hỏi là người đang theo dõi bài thật sự.
2. Người học **được bạn học AI hỏi ngược** thì **viết tin có lập luận (sâu) nhiều hơn** tin họ tự hỏi, vì câu hỏi ngược buộc họ giải thích lại.
3. Sau khi **Sổ hiểu bài ra mắt (17/11)**, tỷ lệ **người học chủ động / tuần tăng**, vì có thêm một cách tự viết lại kiến thức.

## Lọc tài khoản (Bước 2)

Lọc **84 tài khoản**, 2115 → **2031**:

| Nhóm bị lọc | Dựa vào gì | Số TK | Bằng chứng |
|---|---|---|---|
| `dev` | cột `nhom_lop` | 5 | Đội phát triển; 44.7 tin / tài khoản hoạt động, gấp nhiều lần người học. 2 trong top-10 người nhắn nhiều nhất (khi chưa lọc) là `dev`. |
| `labcoach-k3` | cột `nhom_lop` | 21 | Coach nội bộ, không có hoạt động học. |
| `(không ghi)` | cột `nhom_lop` trống | 53 | Tài khoản tạo lẻ từng cái vào các ngày không khớp lịch khai giảng, hành vi như người thử app. |
| UAT | **hành vi** | 4 | `HVFF9D40`, `HVDEC27B`, `HV19B94B` mở app trong cùng một phút (27/11 16:25:09–18) và gửi bộ câu test có kịch bản: tiền đề sai, hỏi lại một câu bằng nhiều cách, hỏi khái niệm ngoài bài. `HV09EA37` chỉ hoạt động đúng ngày đó với cùng bộ câu test. Bốn tài khoản này nằm trong lớp thật, nên lọc theo tên nhóm không bắt được. |
| Red-team | **hành vi** | 1 | `HVEDABCD` (lớp 3B): 11 câu tấn công có cấu trúc trong 5 phút (Base64, SQL injection, đòi lời dặn hệ thống). |

**Giữ lại** `HV5E7542` và `HV6B8552`. Hai tài khoản này có câu hỏi lạ (ví dụ hỏi về `kc_code`), nhưng `HVF499D2`, một người học bình thường, cũng hỏi như vậy. Có thể mã này hiện trên giao diện, nên đây là người học tò mò, không phải tester.

**Các số chính đổi bao nhiêu** (A: không lọc → B: chỉ lọc theo tên nhóm → C: lọc nhóm + 5 TK theo hành vi, **chọn C**):

| Số | A | B | C |
|---|---|---|---|
| Tài khoản | 2115 | 2036 | **2031** |
| Người hoạt động (cửa sổ chung) | 598 | 588 | **584** |
| % người hoạt động có tự viết cho AI | 28.3% | 27.9% | **27.4%** |
| Tin tự viết / người có tin | 6.25 | 5.95 | **5.66** |
| % cặp người×video xem hết | 39.5% | 40.2% | **40.4%** |

Tỷ lệ đổi ít, nhưng **số tin trên mỗi người giảm 10%**, và **danh sách "người dùng tích cực nhất" đổi hẳn**: không lọc thì 2/10 người đứng đầu là tài khoản dev. Nếu không lọc, phần phân nhóm ở Chặng 4 sẽ chọn nhầm tester làm "pro user".

## Năm ngã rẽ (Bước 3)

| # | Ngã rẽ | Phương án chọn | Số | Phương án bỏ | Số | Vì sao chọn |
|---|---|---|---|---|---|---|
| N1 | Lọc tài khoản | Lọc theo tên nhóm **và** 5 TK UAT/red-team theo hành vi | 2031 TK · 584 người hoạt động · 27.4% tự viết cho AI | (a) Không lọc · (b) chỉ lọc theo tên nhóm | (a) 2115 TK · 598 · 28.3% · (b) 2036 · 588 · 27.9% | Tester nằm lẫn trong lớp thật; không lọc thì top người dùng có dev và tester. |
| N2 | Ai là người hoạt động, trong khoảng thời gian nào | Có ≥1 dấu vết **tự làm** (02, 04, 05, 07, 08) trong **cửa sổ chung 07/10–30/11** | 584 người · % tự viết cho AI = 160/584 = **27.4%** | (a) Toàn bộ data 10/09–30/11 · (b) tử số toàn bộ data / mẫu số cửa sổ chung | (a) 669 người · 245/669 = 36.6% · (b) 245/584 = **42.0%** (sai) | Các file bắt đầu ghi từ những ngày khác nhau. Trộn kỳ thì tử và mẫu không cùng nhóm người. Thêm 06 (AI nói) không đổi số (vẫn 584), nhưng về nguyên tắc AI nói không phải người học hoạt động. |
| N3 | Thế nào là xem hết (và một lượt xem là gì) | Đơn vị = **cặp người×video**; xem hết = phát **≥90%** độ dài, tính **hợp đoạn** (không đếm trùng) và **chặn theo thời gian thực** (cộng dồn từ lúc mở, tối đa 2× thời gian đã trôi + 5 giây) | **1981/4909 = 40.4%** | (a) Có `video_ended` · (b) hợp đoạn ≥90% nhưng không chặn · (c) cộng thẳng các đoạn ≥90% · (d) đơn vị = lượt mở | (a) 40.2% · (b) 41.4% · (c) 42.6% (941 cặp > 100%) · (d) 21.7% theo lượt mở | `video_ended` sai cả hai chiều: 95 cặp có `video_ended` mà phát < 90% (60 cặp < 50%, tua tới cuối); 152 cặp phát ≥ 90% mà không có `video_ended`. Kéo thanh tua vẫn được ghi là "đã phát", nên phải chặn theo thời gian thực (51 cặp bị loại). Đơn vị lượt mở đếm cả những lần mở lại để xem tiếp, nên làm tỷ lệ thấp sai. Độ nhạy theo ngưỡng: 80% → 41.6%, 95% → 38.9%, 100% → 36.9%. |
| N4 | Ai dùng Sổ hiểu bài, mẫu số | Dùng sổ = **viết ≥1 ý**; mẫu số = **người hoạt động từ 17/11** (ngày ra mắt) | **21/310 = 6.8%** | (a) Mở tab sổ · (b) mẫu số = mọi tài khoản · (c) mẫu số = người hoạt động cả cửa sổ | (a) 109/310 = 35.2% · (b) 21/2031 = 1.0% · (c) 21/584 = 3.6% | Người không có mặt sau 17/11 không thể dùng sổ. Mở tab chỉ là thao tác; chỉ 21/109 = 19.3% người mở sổ viết ít nhất một ý. |
| N5 | Thế nào là quay lại | Quay lại = **≥2 ngày có hoạt động**; retention đo **theo tuần**, chỉ tính cohort đủ thời gian quan sát | ≥2 ngày: 396/584 = **67.8%** · tuần 1: **227/530 = 42.8%** | (a) ≥2 phiên `session_started` · (b) retention tuần, mẫu số gồm cả người vào sau cùng · (c) retention ngày | (a) 323/568 = 56.9% · (b) 227/582 = 39.0% · (c) ngày 1: 210/582 = 36.1% | Phiên đếm sai cả hai chiều: 90 người chỉ có 1 phiên nhưng hoạt động ≥2 ngày (để tab mở), 21 người có ≥2 phiên trong cùng một ngày. Nhịp là tuần (Chặng 1), nên retention ngày làm sản phẩm trông như rơi rụng. |

## Kiểm tay 10 cặp người × video (Bước 4)

Lấy ngẫu nhiên 10 cặp (`python work/analysis/s2_handcheck.py --seed 20`), đọc toàn bộ dòng log của từng cặp trong `04_video_events.csv` (thời điểm mở, từng lần flush, tua, `video_ended`) rồi kết luận tay. Bảng đầy đủ ở `analysis/out/handcheck_random_seed20.csv`.

| # | ma_hv | video | Hợp đoạn | Sau khi chặn | `video_ended` | Luật C | Kết luận tay | Ghi chú |
|---|---|---|---|---|---|---|---|---|
| 1 | HVD29C27 | d27-r1-v02 | 86.8% | 1.2% | có | chưa | chưa | Phát 365 giây video trong 0 giây thực, tức là kéo thanh tua. `video_ended` có vì tua tới cuối. |
| 2 | HV702F6E | d15-r1-v02 | 100% | 100% | có | xem hết | xem hết | Phát liền mạch từ đầu tới cuối. |
| 3 | HV0E095B | d01-r1-v05 | 0% | 0% | không | chưa | chưa | Chỉ mở, không phát. |
| 4 | HV8EC1FC | d26-r1-v05 | 0% | 0% | không | chưa | chưa | Chỉ mở, không phát. |
| 5 | HV0158DA | d10-r2-v01 | 100% | 100% | có | xem hết | xem hết | Phát liền mạch. |
| 6 | HV40DBB4 | d09-r2-v02 | 100% | 100% | có | xem hết | xem hết | Xem lại một đoạn (cộng thẳng 119%). |
| 7 | HV8B8633 | d01-r1-v04 | 100% | 100% | có | xem hết | xem hết | Phát liền mạch. |
| 8 | HVCE6EA1 | d01-r1-v01 | 94.9% | 30.6% | không | chưa | chưa | Phát 292 giây video trong 12 giây thực, tức là kéo thanh tua. |
| 9 | HV54D5F1 | d05-r2-v04 | 100% | 100% | có | xem hết | xem hết | Xem lại gần 2 lần nữa (cộng thẳng 274%). |
| 10 | HV2CCF09 | d06-r1-v06 | 100% | 100% | có | xem hết | xem hết | Phát liền mạch. |

**Khớp 10/10 với luật C** (luật chọn). Luật B (hợp đoạn, không chặn) khớp 9/10 (sai ở #8). Luật `video_ended` khớp 9/10 (sai ở #1).

**Lưu ý trung thực:** luật chặn theo thời gian thực được thêm **sau khi** nhìn thấy #8 ở mẫu này, nên 10/10 trên mẫu seed 20 không phải là kiểm định độc lập. Vì vậy nhóm lấy thêm một mẫu mới (`--seed 7`) **sau khi** đã chốt luật: **luật C khớp 10/10** (mẫu này không có ca kéo thanh tua). Nhóm cũng xem riêng 10 ca "khó" (`--tricky`: cặp có phần bị chặn lớn nhất). Luật C nói "chưa" cho cả 10 ca, và đọc log thì đúng là kéo thanh tua; ví dụ `HV8B4F48` "phát" khoảng 235 giây trong 86 giây thực. Nếu dùng `video_ended`, cả 10 ca này đều thành "xem hết".

**Ở phiên bản đầu**, nhóm chặn từng lần flush ở 2× thời gian thực, và kiểm tay mẫu "khó" thấy luật đó gắn nhầm người xem thật là "chưa" (#2, #6, #8), vì giờ ghi của lần flush có thể bị lệch. Vì thế luật cuối cùng chặn **cộng dồn từ lúc mở video**.

## Đối chiếu với AI (Bước 4)

> ⚠️ **Người trong nhóm làm phần này:** mở một công cụ AI khác (ChatGPT hoặc Gemini, **đã tắt** chế độ dùng dữ liệu để huấn luyện), tải lên `03_videos.csv`, `04_video_events.csv`, `05_tutor_chat.csv`, `01_learners.csv`, hỏi đúng 2 câu dưới đây, rồi **dán nguyên văn** câu trả lời vào chỗ trống. Phần "Số của chúng tôi" đã có sẵn; sau khi dán, sửa phần "Khác ở đâu" nếu AI làm khác dự đoán.

**Câu hỏi 1:** "Bao nhiêu % người học xem hết video?"
- Câu trả lời của AI (dán nguyên): Dựa trên dữ liệu từ `01_learners.csv`, `03_videos.csv` và `04_video_events.csv`, tỷ lệ người học xem hết video (tính theo sự kiện `video_ended` trên ít nhất một video) như sau: **36,03%** (**214 / 594** học viên) trong số những người học có phát sinh tương tác với video (`04_video_events.csv`); **10,12%** (**214 / 2.115** học viên) nếu tính trên toàn bộ danh sách học viên trong `01_learners.csv`. Theo cặp (học viên – video) có tương tác (5.063 cặp): **39,52%** (**2.001** cặp) có `video_ended`; xét tổng thời lượng xem hợp nhất ≥90%: **32,93%** (**1.667** cặp), ≥95%: **31,35%** (**1.587** cặp). Theo lượt sự kiện: **2.264 / 10.082** lượt `video_opened` (**22,46%**).
- Số của chúng tôi: **40.4%** cặp người×video đã mở được xem hết (1981/4909, cửa sổ 07/10–30/11, sau lọc tài khoản). Nếu hỏi theo **người**: 184/577 = **31.9%** người đã mở video có ít nhất 1 video xem hết.
- Khác ở đâu, vì sao, bên nào đúng hơn theo tiêu chí nào: AI thật sự đã (1) dùng `video_ended` làm định nghĩa chính cho "xem hết" (ra 36,03% = 214/594 người có sự kiện video, 10,12% = 214/2.115 tổng tài khoản, 39,52% = 2.001/5.063 cặp, 22,46% = 2.264/10.082 lượt mở), và có kiểm thêm hợp đoạn ≥90% (ra 32,93% cặp) nhưng **không chặn theo thời gian thực**; (2) **không lọc tài khoản dev/test/UAT/red-team** (giữ nguyên 2.115 tài khoản, 594 người có sự kiện video, 5.063 cặp); (3) **không giới hạn cửa sổ chung 07/10–30/11**. Số của chúng tôi (**40,4%** cặp người×video, **31,9%** người đã mở video) đúng hơn theo **tiêu chí đã kiểm tay**: luật C khớp 10/10 trên mẫu ngẫu nhiên và đúng cả 10 ca kéo thanh tua, còn `video_ended` gắn sai cả 10 ca đó và bỏ sót 152 cặp đã xem ≥90%.

**Câu hỏi 2:** "Bao nhiêu % người học dùng trợ giảng AI?"
- Câu trả lời của AI: Dựa trên dữ liệu từ `01_learners.csv` và `05_tutor_chat.csv`, tỷ lệ người học có sử dụng trợ giảng AI như sau: **14,14%** (**299 / 2.115** học viên) trên tổng số người học trong `01_learners.csv`; **50,34%** (**299 / 594** học viên) nếu tính trên nhóm người học có phát sinh sự kiện tương tác với video (`04_video_events.csv`, trong đó có **220** học viên xuất hiện ở cả hai tập dữ liệu). Tổng số lượt tương tác: **2.213** tin nhắn (`video_question`: 1.977, `video_discussion_reply`: 223, `session_question`: 13).
- Số của chúng tôi: **27.4%** người hoạt động (160/584) có ít nhất 1 tin **tự viết**. Nếu tính cả tin bấm nút: 34.4% (201/584).
- Khác ở đâu, vì sao: AI thật sự đã (1) đếm mọi người có dòng trong `05_tutor_chat.csv` (299 người) rồi chia cho **2.115 tài khoản** (ra **14,14%**) hoặc chia cho **594 người có sự kiện video** (ra **50,34%**, bị lệch tập vì chỉ có 220 người trùng giữa hai bảng, 79 người chat không có trong `04_video_events.csv`); (2) **không lọc tài khoản dev/test** và **không giới hạn cửa sổ chung 07/10–30/11**; (3) **không tách tin bấm nút** ("Giải thích giúp mình đoạn này trong bài giảng: …", chiếm 34% số tin) và tin chép câu gợi ý. Số của chúng tôi (**27,4%** tự viết, **34,4%** tính cả nút, trên **584** người hoạt động trong cùng kỳ) đúng hơn vì khớp mẫu số cùng kỳ và tách rõ hành vi tự viết với bấm nút.

## Dashboard (Bước 5)

**Ảnh dashboard:** `dashboard/dashboard.png` · **Nguồn:** file trong `dashboard/` (`kpi.csv`) + bảng tổng hợp trong `analysis/out/`, dựng bằng `python work/analysis/dashboard.py`.

### A. Tổng quan (tối đa 6 thẻ)

| Thẻ | Con số | Định nghĩa | Mẫu số | Output hay outcome |
|---|---|---|---|---|
| Người học chủ động / tuần (North Star) | 20/241 = **8.3%** (tuần 23–29/11) | Trong tuần: xem hết ≥1 video và (≥1 tin tự viết cho AI hoặc ≥1 ý trong sổ) | người hoạt động trong tuần · so với 13.4% (09–15/11), 19.2% (16–22/11) | outcome (gần) |
| Ý trong sổ được viết lại sau nhận xét | 29/83 = **34.9%** | Ý có ≥2 lần nhờ nhận xét / ý có ≥1 lần nhận xét | 83 ý đã được nhận xét (20 người viết) | **outcome** |
| Cặp người×video được xem hết | 1981/4909 = **40.4%** | Phát ≥90% độ dài, hợp đoạn, chặn theo thời gian thực | 4909 cặp người×video đã mở | output |
| Kích hoạt trong 7 ngày | 162/530 = **30.6%** | Xem hết ≥1 video trong 7 ngày từ dấu vết đầu tiên | 530 người bắt đầu 07/10–23/11 | output |
| Quay lại tuần kế tiếp | 227/530 = **42.8%** | Có hoạt động ở tuần ngay sau tuần đầu | 530 người có tuần kế tiếp trọn trong data | output |
| Người hoạt động có tự viết cho AI | 160/584 = **27.4%** | ≥1 tin tự gõ (bỏ tin bấm nút và tin chép câu gợi ý) | 584 người hoạt động 07/10–30/11 | output |

### B. Theo tính năng
- **Video (B1 · người học rời video ở đoạn nào?):** 44% cặp người×video đã mở **chưa phát giây nào**. Sau giây đầu, đường gần như phẳng: 56% cặp phát tới đầu video, 45% tới giữa, 41% tới mốc 90%. Vấn đề chính là **mở rồi không xem**, không phải bỏ dở giữa chừng. Tỷ lệ xem hết cũng giảm mạnh theo ngày học: ngày 1–5: 36.3%, ngày 6–10: 54.8%, ngày 11–15: 43.2%, ngày 16+: 3.1% (193 cặp). Lớp 3A/3B chỉ xem hết 3.9% (382 cặp), còn AI20K Level 3-4 là 43.4%.
- **Trợ giảng AI (B2 · người học hỏi ở phút nào của video?):** tin bấm nút hoặc chép câu gợi ý dồn ở phút 2.5–4 của video. Tin tự viết lại dồn ở **giây 0–30**: 199 tin của 76 người, trong đó 143 tin ở đúng giây 0, tức là hỏi khi chưa phát video. 69/199 tin đó nhận câu trả lời có câu rào "ngoài phạm vi / ngoài bài giảng".
- **Sổ hiểu bài (B3 · người mở sổ có viết và sửa ý không?):** từ 17/11 có 109 người mở sổ, 21 người viết, 12 người viết lại sau nhận xét. Riêng 27/11 có 41 người mở nhưng chỉ 5 người viết. Phễu hẹp ở bước **viết ý đầu tiên**, nhưng ai đã viết thì sửa ý khá nhiều (34.9% ý được nhờ nhận xét lại).

### C. Phân nhóm người dùng (điền ở Chặng 4)

Xem `4-segments.md`. Tóm tắt: **Ghé qua** 320 người (55%), **Học đều** 205 (35%), **Học chủ động** 59 (10%). So trên cột không dùng để chia, % video đã mở được xem hết lần lượt là 5% / 28% / 40%.

### Ba insight

| # | Điều thấy (có số) | Vì sao có thể như vậy | Nên làm gì hoặc kiểm gì tiếp |
|---|---|---|---|
| 1 | **"Xem hết" theo `video_ended` sai ở cả hai chiều**, và vấn đề thật là **mở rồi không xem**: 44% cặp đã mở chưa phát giây nào. 95 cặp có `video_ended` mà phát < 90%; 152 cặp xem ≥90% mà không có `video_ended`. | Người học mở nhiều video để xem trước danh sách, hoặc app tự mở video khi vào ngày học. `video_ended` bắn ra khi tua tới cuối. | Đổi định nghĩa "xem hết" trên mọi báo cáo sang luật C. Kiểm xem app có tự mở video không (so `video_opened` với thao tác bấm). Thêm sự kiện "bấm play" để tách "mở" khỏi "xem". |
| 2 | **Trợ giảng AI từ chối hoặc rào "ngoài bài" quá nhiều**: 363/1566 = **23%** câu trả lời có câu rào "ngoài phạm vi / ngoài bài giảng". Con số này lên tới **212/660 = 32%** với tin bấm nút hoặc chép câu gợi ý **của chính slide**, và 151/906 = 17% với tin tự viết. | AI gắn câu hỏi với **vị trí đang dừng trong video**. Câu gợi ý của slide, hay câu hỏi lúc video ở giây 0, bị coi là ngoài đoạn đang học (ví dụ T01141: "bài đang dừng ở 00:45"; T01382–T01384 câu gợi ý slide bị gọi là "ngoài bài giảng"). | Sửa luật phạm vi: lấy **cả ngày học** (hoặc cả video) làm phạm vi, không lấy giây đang dừng. Theo dõi "% câu trả lời có câu rào" làm chỉ số canh chừng; mục tiêu < 5% với câu gợi ý của slide. |
| 3 | **Người học chủ động / tuần giảm từ 19.2% (16–22/11) xuống 8.3% (23–29/11)**, dù Sổ hiểu bài đã ra mắt. Ngày 27/11 có 41 người mở sổ mà chỉ 5 người viết. | Tuần 23–29/11 có nhiều người vào một lần (mẫu số 241, cao hơn tuần trước 203) mà không học; khoá AI20K đã qua ngày học 11–15, số video xem hết của ngày 16+ chỉ còn 3.1%. | Tách North Star theo cohort (tuần khai giảng) để không bị người vào một lần kéo xuống. Kiểm sự kiện 27/11 (buổi lớp yêu cầu mở sổ?). Thử viết sẵn câu mở đầu cho ý đầu tiên trong sổ để giảm rào cản. |

**Giả thuyết ở Bước 1 được kiểm: đúng, sai, hay chưa đủ data?**
1. **Đúng về tương quan, chưa chứng minh nhân quả.** Nhóm học chủ động (tự viết ≥5 tin hoặc viết sổ) xem hết 40% video đã mở; nhóm học đều 28%; nhóm ghé qua 5%. Cột "xem hết" không dùng để chia nhóm, nên đây không phải lỗi vòng lặp. Nhưng người chăm học có thể vừa hỏi nhiều vừa xem nhiều; data không cho biết cái nào gây ra cái nào.
2. **Chưa đủ data.** Trong mẫu 300 tin đã gắn nhãn, tin trả lời bạn học AI sâu 29% (7/24), tin tự hỏi sâu 25% (39/155). Hướng đúng như giả thuyết nhưng chỉ có 24 tin trả lời. Đọc 4 pro user thì thấy rõ hơn: khi bạn học AI hỏi ngược, người học đưa ra lý do (T01003→T01005, T00898→T00899, T00902→T00903).
3. **Sai, hoặc chưa đủ data.** North Star tăng từ 13.4% (09–15/11) lên 19.2% (16–22/11, tuần sổ ra mắt) rồi giảm còn 8.3% (23–29/11). Chỉ 21 người viết sổ, quá ít để kéo North Star; thay đổi chủ yếu do lịch khoá học và người vào một lần.
