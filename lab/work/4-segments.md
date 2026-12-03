# Chặng 4 · Phân nhóm, pro user, trả lời sếp

Tính bằng `work/analysis/s4_segments.py`. Phạm vi: 584 người hoạt động trong cửa sổ chung 07/10–30/11, sau lọc tài khoản N1, cùng mẫu số với dashboard. Bảng số ở `analysis/out/segments_summary.csv`, `segments_compare.csv`, `learner_features.csv` (chỉ mã giả và số đếm).

## Định nghĩa nhóm

Chia theo **hai trục**: độ đều đặn (nhịp tuần, Chặng 1) và mức chủ động (tự viết cho AI, viết sổ). Các cột video, tin bấm nút, độ sâu nhãn A **không** dùng để chia, để phần so sánh bên dưới không bị vòng lặp.

| Nhóm | Định nghĩa (tính được) | Số người | % trên người hoạt động |
|---|---|---|---|
| **Ghé qua** | Hoạt động ở < 2 tuần khác nhau **hoặc** < 3 ngày | 320 | 54.8% |
| **Học đều** | Không phải ghé qua, và tự viết cho AI < 5 tin, và không viết ý nào trong sổ | 205 | 35.1% |
| **Học chủ động** (pro user) | Không phải ghé qua, **và** (≥ 5 tin tự viết cho AI, gồm cả trả lời bạn học AI, bỏ tin bấm nút và tin chép, **hoặc** ≥ 1 ý trong Sổ hiểu bài) | 59 | 10.1% |

Ngưỡng 5 tin tự viết gần mức top 10% trong số người có tin tự viết (trung vị 3, p75 7, p90 14). Ngưỡng 2 tuần / 3 ngày theo nhịp tuần: trung vị 1 ngày hoạt động mỗi tuần, nên 3 ngày qua 2 tuần là đã quay lại nhiều hơn một người bình thường.

**Đã kiểm nhóm pro user không lẫn tài khoản test, UAT, nội bộ:**
- Phân nhóm chạy **sau** lọc N1, nên đã bỏ `dev`, `labcoach-k3`, `(không ghi)` và 5 tài khoản UAT/red-team (xem `2-metrics-dashboard.md`).
- `nhom_lop` của 59 người: 58 người AI20K Level 3-4, 1 người 3B. Không còn tài khoản nội bộ.
- Đọc toàn bộ log của 4 người được chọn. Không ai hoạt động trong phút UAT 27/11 16:25, không ai gửi câu tấn công hay câu test có kịch bản. Cả 4 hoạt động rải trên 2–3 tuần theo lịch ngày học.
- Trường hợp cần chú ý là `HV2F457E` (nhắn nhiều nhất, 48 tin tự viết, 43% tin không về bài). Nhóm giữ lại vì người này học theo lịch lớp suốt 15 ngày trong 3 tuần, có mở 17 video và hỏi đúng nội dung bài ở nhiều tin. Đây là người học thật nhưng dùng AI kiểu trò chuyện, không phải tester.

## So sánh ba tính năng giữa các nhóm

Trung bình mỗi người. Cột *in nghiêng* là cột **dùng để chia**, chỉ để mô tả; các cột còn lại **không** dùng để chia.

| Nhóm | Video | Trợ giảng AI | Sổ hiểu bài |
|---|---|---|---|
| **Ghé qua** (320) | Mở 4.1 video, xem hết 0.4 (trung vị 0); **4.8%** video đã mở được xem hết | *Tự viết 0.6 tin*; bấm nút/chép 0.1 tin; trả lời bạn học AI 0.01 | *1% viết ≥1 ý* |
| **Học đều** (205) | Mở 12.5, xem hết 6.4 (trung vị 1); **27.5%** video đã mở được xem hết | *Tự viết 0.5 tin*; bấm nút/chép **1.8 tin**; trả lời bạn học AI 0.05. Trong mẫu 300: 84% tin của nhóm là thụ động (`bam_nut`, `dap_ngan`), 0% kiến tạo (n = 64 tin) | *0%* |
| **Học chủ động** (59) | Mở 17.6, xem hết 9.1 (trung vị 5); **40.1%** video đã mở được xem hết | *Tự viết 10.3 tin*; bấm nút/chép 4.2 tin; trả lời bạn học AI 2.6. Trong mẫu 300: 22.6% tin kiến tạo (n = 146 tin) | *29% viết ≥1 ý* |

Đọc bảng: nhóm học chủ động xem hết video gấp khoảng 1.5 lần nhóm học đều (40% so với 28%), và **cũng bấm nút nhiều hơn** (4.2 so với 1.8). Như vậy người chủ động dùng **mọi** công cụ nhiều hơn, chứ không phải bỏ nút để tự gõ. Nhóm học đều quay lại đều đặn và xem video, nhưng gần như chỉ bấm nút khi tương tác với AI.

## Chân dung 4 pro user (mỗi người đọc 2)

Bốn người được chọn trong nhóm học chủ động, theo 4 kiểu dùng khác nhau: dùng đủ cả ba tính năng, chỉ trò chuyện với bạn học AI, hỏi nối tiếp, và nhắn nhiều nhất. Log để đọc nằm ở `work/_private/pro_users/` (không push). Nhãn A gắn cho **mọi** tin của 4 người theo bộ nhãn A (prompt v2). Bảng số ở `analysis/out/pro_users_labelA_counts.csv`.

| Mã | Học lúc nào, bao lâu một lần | Hỏi gì, ở đâu | Nhãn A của các tin (bao nhiêu tin mỗi mức) | Sâu thật hay chỉ nhắn nhiều | Dùng AI để hiểu hay để lấy đáp án | Chấm 5 câu trả lời của AI | Người đọc |
|---|---|---|---|---|---|---|---|
| `HVFE6ABE` | 15 ngày trong 3 tuần. Học sáng sớm (5–8 giờ) và tối muộn (22–23 giờ). Xem hết **53/57** video đã mở. | Bôi đen slide để hỏi (30 tin bấm nút); dùng nút "Vì sao mình chọn sai" khoảng 11 lần. Viết **19 ý** trong sổ, nhờ nhận xét 29 lần, bấm "nghe lại" 10 lần. | coc_loc 0 · ngoai_bai 0 · bam_nut 30 · dap_ngan 1 · tu_hoi 9 · hoi_sau 5 · neu_y_rieng 6 (51 tin) | **Sâu thật**: 11/21 = 52% tin tự viết là kiến tạo; viết lại ý trong sổ sau nhận xét. | **Để hiểu**: hỏi vì sao sai thay vì xin đáp án; tự viết lại ý rồi nhờ chấm. | **2/5 tốt.** Tốt: T00830, T01491. Kém: T00833 (từ chối vì "ngoài đoạn đang xem"), T00972 (mở đầu bằng lời chào lạ, lạc giọng), T01877 (trả lời câu quiz thay vì nhận xét ý trong sổ). | Người 1 |
| `HV2CCF09` | 5 ngày, dồn thành 2 đợt (sáng 11/11 và tối 15/11). Xem hết 21/24 video. | Không bấm nút lần nào. **30 tin trả lời bạn học AI**: tranh luận lại câu hỏi bạn học AI đặt ra trong video. | coc_loc 0 · ngoai_bai 0 · bam_nut 0 · dap_ngan 20 · tu_hoi 1 · hoi_sau 3 · neu_y_rieng 14 (38 tin) | **Nửa sâu**: 17/38 = 45% kiến tạo, nhưng 20 tin là đáp ngắn theo khuôn. Khi bạn học AI hỏi "vì sao" thì người này mới đưa lý do. | **Để đối chiếu cách hiểu**: không xin đáp án, trả lời rồi chờ AI phản hồi. | **5/5 tốt** (T00978, T00980, T00994, T01420, T01011): bạn học AI hỏi ngược đúng chỗ, không làm hộ. | Người 1 |
| `HVE1F2C5` | 12 ngày trong 3 tuần, quanh giờ trưa. Xem hết 14/21 video. | Hỏi nối tiếp (10 tin `hoi_sau`), trả lời bạn học AI 11 lần, có hỏi ở đoạn đang dừng trong video. | coc_loc 0 · ngoai_bai 0 · bam_nut 3 · dap_ngan 9 · tu_hoi 7 · hoi_sau 10 · neu_y_rieng 5 (34 tin) | **Sâu thật**: 15/31 = 48% tin tự viết là kiến tạo; hỏi tiếp tới khi hiểu. | **Để hiểu**: hỏi "vì sao", xin ví dụ khác. | **3/5 tốt.** Tốt: T00884, T00885, T01730. Kém: T01141 (từ chối vì "bài đang dừng ở 00:45"), T01725 (lặp câu khen "chọn A là đúng" mà không đưa ví dụ người học xin, lặp lại ở T01726–T01728). | Người 2 |
| `HV2F457E` | 15 ngày trong 3 tuần. Chỉ xem hết **4/17** video. | Người nhắn nhiều nhất (48 tin tự viết). Nhiều tin gửi ở **giây 0** của video, tức là chưa xem đã hỏi. 43% tin không về bài. | coc_loc 8 · ngoai_bai 13 · bam_nut 1 · dap_ngan 1 · tu_hoi 23 · hoi_sau 2 · neu_y_rieng 1 (49 tin) | **Chỉ nhắn nhiều**: chỉ 3/48 = 6% kiến tạo. | **Trò chuyện / thử AI**: phần lớn hỏi một lần rồi sang chuyện khác, ít đi tiếp. | **3/5 tốt.** Tốt: T00987, T00918, T01336. Kém: T01381 (trả lời lệch sang đoạn khác của video), T01382 (gọi câu gợi ý của chính slide là "ngoài bài giảng"). | Người 2 |

> ⚠️ Mỗi người trong nhóm phải **tự mở log** trong `work/_private/pro_users/` của 2 người mình phụ trách, đọc lại, và sửa ô nào không đồng ý (đặc biệt cột "Sâu thật hay chỉ nhắn nhiều" và "Chấm 5 câu trả lời"). Nhãn A ở đây do model gắn; người đọc phải chịu trách nhiệm.

## So với số đông

- **Độ sâu:** trong mẫu 300 tin ngẫu nhiên, **15.7%** tin là kiến tạo (`hoi_sau`, `neu_y_rieng`), và **24%** nếu chỉ tính tin tự viết. Ba pro user `HVFE6ABE`, `HV2CCF09`, `HVE1F2C5` đạt **45–52%**, cao khoảng gấp đôi. `HV2F457E` chỉ đạt **6%**, thấp hơn số đông, dù nhắn nhiều nhất. Như vậy **nhắn nhiều không bằng học sâu**: nếu đo "người dùng AI tích cực" bằng số tin thì người đứng đầu lại là người nông nhất.
- **Video:** pro user sâu xem hết 67–93% video đã mở; trung bình nhóm học chủ động là 40%, học đều 28%, ghé qua 5%. `HV2F457E` chỉ 24%, gần nhóm học đều.
- **Bạn học AI:** chỉ **6.8%** người hoạt động (40/584) từng trả lời bạn học AI, nhưng cả 3 pro user sâu đều trả lời nhiều. Riêng `HV2CCF09` có 30 tin trả lời.
- **Sổ hiểu bài:** số đông gần như không viết (21/310 = 6.8% người hoạt động từ 17/11). `HVFE6ABE` một mình viết 19 ý.

## Insight (mỗi insight có ít nhất 2 mã tin từ 2 người khác nhau)
1. **Trợ giảng AI gắn câu hỏi với vị trí đang dừng trong video, nên từ chối nhầm hoặc trả lời lệch, kể cả với pro user.** Ví dụ: T00833 (`HVFE6ABE`), T01141 (`HVE1F2C5`, bị từ chối vì "bài đang dừng ở 00:45"), T01381 và T01382 (`HV2F457E`, câu gợi ý của chính slide bị gọi là "ngoài bài giảng"). Trên toàn bộ: **363/1566 = 23%** câu trả lời có câu rào "ngoài phạm vi / ngoài bài giảng"; tỷ lệ này là **212/660 = 32%** với tin bấm nút hoặc chép câu gợi ý của slide. Người hỏi sâu nhất cũng bị chặn, nên lỗi này trực tiếp làm giảm việc học chủ động.
2. **Khi bạn học AI hỏi ngược, người học đưa ra lý do; đây là cách tạo tin kiến tạo hiệu quả nhất mà nhóm thấy.** Ví dụ: T01003 → T01005 (`HV2CCF09`), T00898 → T00899 (`HVE1F2C5`), T00902 → T00903 (`HVFE6ABE`), T00995 → T00997 (`HV2F457E`, người nông nhất cũng trả lời có ý). Trong mẫu 300, tin trả lời bạn học AI sâu 29% (7/24), so với 25% (39/155) ở tin tự hỏi. Nhưng chỉ 6.8% người hoạt động từng trả lời, nên tính năng có tác dụng mà ít người chạm tới.

**Đề xuất cho sản phẩm:** (1) **Sửa luật phạm vi của trợ giảng**: lấy cả ngày học / cả video làm phạm vi, không lấy giây đang dừng; câu gợi ý của slide không bao giờ bị coi là "ngoài bài". Đo bằng % câu trả lời có câu rào, mục tiêu < 5% với câu gợi ý slide. (2) Sau khi người học bấm nút "Giải thích phần này", **cho bạn học AI hỏi ngược một câu** ("Bạn thử nói lại bằng ví dụ của mình?"), để biến 34% tin bấm nút thành cơ hội tạo tin kiến tạo. Đo bằng % người hoạt động trả lời bạn học AI (hiện 6.8%) và % tin kiến tạo trong mẫu gắn nhãn.

**Sự kiện còn thiếu:** **kết quả câu hỏi popup trong video (người học trả lời đúng hay sai, lần thử thứ mấy).** Hiện log chỉ có `tua_qua_cau_hoi` và tin "Vì sao mình chọn sai", không có đúng/sai. Thiếu sự kiện này thì không đo được "hiểu bài" trực tiếp, chỉ đo được hành vi. Kèm theo: sự kiện **bấm play** để tách "mở video" khỏi "xem video" (44% cặp đã mở chưa phát giây nào).

## Trả lời sếp (Bước 3)

**Câu hỏi:** Sản phẩm có đang giúp người học hiểu bài trước buổi lớp không, và tính năng AI có đáng đầu tư tiếp không?

**Kết luận** (Có / Không / Chưa đủ chứng cứ): **Chưa đủ chứng cứ để nói "giúp hiểu bài", nhưng có tín hiệu tích cực ở một nhóm nhỏ.** Data đo được hành vi học (xem hết, tự hỏi, viết lại), không đo được kết quả hiểu bài, vì log không ghi đúng/sai của câu hỏi popup. Tính năng AI **đáng đầu tư tiếp, nhưng vào chất lượng (bớt từ chối nhầm, hỏi ngược nhiều hơn), chưa nên vào tính năng mới**. Người học chủ động dùng AI sâu gấp đôi số đông, nhưng chỉ khoảng 1/4 người hoạt động tự viết cho AI, và gần 1/4 câu trả lời của AI có câu rào "ngoài bài".

| Con số chứng minh | Định nghĩa | Mẫu số |
|---|---|---|
| **40.4%** (1981/4909) cặp người×video được xem hết | Phát ≥90% độ dài, hợp đoạn, chặn phần phát nhanh hơn 2× thời gian thực (kiểm tay khớp 10/10) | 4909 cặp người×video đã mở, 07/10–30/11, sau lọc tài khoản |
| **27.4%** (160/584) người hoạt động tự viết cho AI; trong tin tự viết chỉ **24%** là kiến tạo (pro user sâu: 45–52%) | ≥1 tin tự gõ (bỏ tin bấm nút và tin chép câu gợi ý); kiến tạo = nhãn `hoi_sau` / `neu_y_rieng` | 584 người hoạt động; độ sâu trên mẫu 300 tin ngẫu nhiên (194 tin tự viết) |
| **34.9%** (29/83) ý trong sổ được viết lại sau nhận xét, nhưng chỉ **6.8%** (21/310) người viết sổ | Ý có ≥2 lần nhờ nhận xét / ý có ≥1 lần nhận xét | 83 ý đã được nhận xét; 310 người hoạt động từ ngày ra mắt 17/11 |

**Một đề xuất cho đội sản phẩm:** Sửa luật phạm vi của trợ giảng AI (phạm vi = cả ngày học, không phải giây đang dừng), và sau mỗi lần bấm nút giải thích thì cho bạn học AI hỏi ngược một câu. Đo trong 2 tuần: % câu trả lời có câu rào (hiện 23%), % người hoạt động trả lời bạn học AI (hiện 6.8%), North Star tuần (hiện 8.3%).

**Một điều tracking còn thiếu:** Ghi **kết quả câu hỏi popup trong video** (đúng/sai, lần thử thứ mấy, theo `ma_hv` × `video` × câu hỏi). Có sự kiện này thì mới so được "người hỏi AI sâu có trả lời đúng nhiều hơn không", tức là trả lời trực tiếp câu "có giúp hiểu bài không".
