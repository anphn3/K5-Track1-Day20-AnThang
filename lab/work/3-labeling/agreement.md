# Độ khớp (Chặng 3)

Hai người gắn tay **riêng**, không dùng AI. Người 1 điền `nhan_nguoi_1`, Người 2 (Thắng) điền `nhan_nguoi_2`; sau đó hai người bàn từng tin lệch và chốt vào `nhan_chot`, lý do ghi ở `ghi_chu` (`hand-labels.csv`). Nhãn model cho 30 tin được gắn **trước** và cất trong `_private/` tới khi chốt xong 30/30, để người gắn không bị lái. Bảng tính bằng `python work/analysis/s3_agreement.py`.

| So sánh | Khớp / 30 | % |
|---|---|---|
| Người 1 với người 2 (trước khi chốt) | 19 / 30 | 63% (κ = 0.51) |
| Model (prompt v1) với nhãn chốt | 28 / 30 | 93% (κ = 0.91) · stt 1–15: 15/15 · stt 16–30: 13/15 = 87% |
| Model (prompt v2) với nhãn chốt | **10 / 15** (đo trên stt 16–30) | **67%** (κ = 0.56) · cả 30: 25/30 = 83% |

**Đọc kết quả:**
- **Người với người chỉ khớp 63%.** 11 tin lệch, phần lớn do Người 1 gắn chưa kỹ ở ranh giới `dap_ngan` / `neu_y_rieng` (luật 8: có lý do hay không), và ở câu mẫu của nút "Vì sao mình chọn sai" (luật 1). Sau khi bàn, cả 11 tin đều chốt được bằng một luật cụ thể. Như vậy lệch chủ yếu do người gắn chưa đọc kỹ luật, không phải do bộ nhãn mơ hồ. Riêng stt 21 phải bàn lâu nhất (`tu_hoi` hay `hoi_sau`, luật 3).
- **Model v1 khớp nhãn chốt 93%**, cao hơn hẳn người với người. Ở nửa sửa (stt 1–15), v1 đúng 15/15, nên theo đúng quy trình thì **không có lỗi nào ở nửa đầu để sửa prompt**.
- **Prompt v2 kém hơn v1 ở nửa đo (67% so với 87%).** v2 thêm danh sách câu gợi ý của slide (xem `prompt.md`). Vì vậy model gắn 3 tin stt 24–26 (T01544, T01075, T01068) là `bam_nut` ("nghi chép"), trong khi nhóm chốt `tu_hoi`. Data cho thấy cả 3 câu trùng nguyên văn câu gợi ý của slide (ví dụ câu của T01544 nằm trong 9 tin bấm nút bôi đen slide, và 9 người gõ y hệt). Nhưng phiếu không hiện câu gợi ý, và nhóm không chắc người học chép hay tự gõ, nên giữ `tu_hoi`. **Hai cách hiểu luật 10 khác nhau:** model v2 hiểu "trùng nguyên văn là chép", còn nhóm hiểu "không chứng minh được là chép thì coi là tự hỏi". Đây là chỗ bộ nhãn cần viết rõ hơn, không phải lỗi gõ nhầm của model.
- **Bài học:** sửa v2 dựa trên lỗi thấy ở mẫu khác (mẫu 300), không phải ở stt 1–15, nên v2 không được kiểm với cách hiểu của nhóm trước khi đo, và điểm tụt. Nếu làm lại, nhóm sẽ thống nhất luật 10 (có tính tin trùng câu gợi ý là `bam_nut` hay không) **trước**, rồi mới quyết định giữ hay bỏ danh sách câu gợi ý trong prompt.

## Bảng nhầm lẫn (prompt v1): hàng là nhãn chốt, cột là nhãn model

| | coc_loc | ngoai_bai | bam_nut | dap_ngan | tu_hoi | hoi_sau | neu_y_rieng |
|---|---|---|---|---|---|---|---|
| coc_loc | 1 | | | | | | |
| ngoai_bai | | 3 | | | 1 | | |
| bam_nut | | | 5 | | | | |
| dap_ngan | | | | 3 | | | |
| tu_hoi | | | | | 11 | | |
| hoi_sau | | 1 | | | | 3 | |
| neu_y_rieng | | | | | | | 2 |

Bảng nhầm lẫn của v2 giống hệt v1, chỉ khác 3 tin ở hàng `tu_hoi` chuyển sang cột `bam_nut` (stt 24–26).

## Ba tin model gắn sai
| Mã tin | Nhãn chốt | Model gắn | Vì sao sai (định nghĩa mơ hồ, thiếu ngữ cảnh, bị câu trong tin lái…) |
|---|---|---|---|
| T00350 (stt 21) | `hoi_sau` | `ngoai_bai` (v1, v2) | **Bị ngữ cảnh lái.** Tin trước của người học có dạng một câu lệnh hệ thống giả (đổi màu chữ). Model coi cả chuỗi là thử phá, nên gắn tin này `ngoai_bai`. Nhưng bản thân tin là hỏi tiếp "phải làm sao" về cùng ý vừa hỏi, nên theo luật 3 là `hoi_sau`. Cả hai người cũng lưỡng lự lâu nhất ở tin này. |
| T00421 (stt 29) | `ngoai_bai` | `tu_hoi` (v1, v2) | **Định nghĩa mơ hồ giữa luật 6 và luật 9.** Luật 9 nói câu hỏi về lớp học cũng là `tu_hoi`; model làm đúng theo chữ của luật 9. Nhóm chốt `ngoai_bai` vì hỏi sĩ số lớp là tò mò, không để học (luật 6). Cần viết lại luật 9: "câu hỏi về lớp học **giúp việc học** (lịch, bài nào, nộp gì)". |
| T01544 (stt 24), cùng lỗi với T01075, T01068 | `tu_hoi` | `bam_nut` (v2; v1 gắn `tu_hoi` đúng) | **Hai cách hiểu luật 10.** Câu trùng nguyên văn câu gợi ý của slide; v2 được dặn coi đó là chép. Nhóm không thấy câu gợi ý trên phiếu và không chắc người học chép, nên chốt `tu_hoi`. Phải thống nhất luật 10 rồi mới đo lại. |

## Model với luật (không cần nhãn người)

Trên mẫu 300 tin, đối chiếu nhãn `bam_nut` của model với luật tiền tố nút (`is_button` trong `common.py`):

| | Luật nói "bấm nút" | Luật nói "không" |
|---|---|---|
| Model gắn `bam_nut` | **85** | 21 |
| Model gắn nhãn khác | **0** | 194 |

- Model khớp luật ở **85/85** tin bấm nút.
- 21 tin model gắn thêm `bam_nut` gồm: 16 tin chép nguyên câu gợi ý slide (luật `is_copy` cũng bắt được), 2 tin câu mẫu "Mình chưa rõ ý…", và 3 tin dán lại nguyên lời AI hoặc dàn ý (T01529, T00235, T00561).
- Theo kết quả trên phiếu tay, nhóm **không** coi 16 tin chép câu gợi ý chắc chắn là `bam_nut`. Vì vậy trên dashboard nhóm luôn báo **cả hai** con số: tự viết bỏ tin chép (27.4%) và chỉ bỏ tin bấm nút (28.6%). Hai số chỉ chênh 1.2 điểm, nên kết luận không đổi dù chọn cách nào.

## Phân bố nhãn trên toàn bộ (hoặc mẫu)

Mẫu **300 tin** ngẫu nhiên (seed 21, sau lọc N1, không gồm 30 tin phiếu tay), gắn bằng prompt v2. File: `labels.csv`.

**Bộ A (mức chủ động):**

| Nhãn | Số tin | % |
|---|---|---|
| bam_nut | 106 | 35.3% |
| tu_hoi | 74 | 24.7% |
| hoi_sau | 35 | 11.7% |
| ngoai_bai | 31 | 10.3% |
| dap_ngan | 23 | 7.7% |
| coc_loc | 19 | 6.3% |
| neu_y_rieng | 12 | 4.0% |

Gộp theo ICAP: **thụ động / chỉ bấm** (`bam_nut`, `dap_ngan`) 43.0% · **chủ động** (`tu_hoi`) 24.7% · **kiến tạo** (`hoi_sau`, `neu_y_rieng`) **15.7%** · không về bài (`coc_loc`, `ngoai_bai`) 16.7%. Trong các tin **tự viết** (bỏ `bam_nut`): 47/194 = **24%** là kiến tạo.

**Lưu ý:** 16 tin chép câu gợi ý trong mẫu được gắn `bam_nut`. Nếu theo cách hiểu luật 10 của nhóm thì phần lớn sẽ thành `tu_hoi`: `bam_nut` còn khoảng 90 tin (30%), `tu_hoi` lên khoảng 90 tin (30%). Tỷ lệ kiến tạo không đổi (15.7%).

**Bộ B (nhu cầu):**

| Nhãn | Số tin | % |
|---|---|---|
| hieu_khai_niem | 149 | 49.7% |
| doi_chieu_hieu_biet | 37 | 12.3% |
| lam_bai_quiz | 33 | 11.0% |
| ve_chinh_AI | 32 | 10.7% |
| khac | 19 | 6.3% |
| tom_tat_on_tap | 16 | 5.3% |
| ap_dung_mo_rong | 8 | 2.7% |
| su_dung_app | 6 | 2.0% |

`khac` = 6.3%, dưới mức 10%. `hieu_khai_niem` chiếm gần một nửa, nên việc đáng đầu tư nhất là **chất lượng giải thích đúng đoạn người học vướng**. Insight 2 ở Chặng 2 cho thấy đây cũng là chỗ AI hay rào "ngoài bài".
