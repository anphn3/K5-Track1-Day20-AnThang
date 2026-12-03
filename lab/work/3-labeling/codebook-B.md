# Bộ nhãn B · Người học cần gì khi nhắn AI

**Cách lấy 50 tin:** từ `05_tutor_chat.csv`, sau khi lọc tài khoản theo N1 (bỏ `dev`, `labcoach-k3`, `(không ghi)` và 5 tài khoản UAT/red-team, xem `2-metrics-dashboard.md`), bỏ 30 tin của phiếu gắn tay, rồi lấy ngẫu nhiên 50 tin bằng `pandas.sample(50, random_state=20)` (`work/analysis/s3_prepare.py`, `SEED = 20`). Mẫu có cả tin bấm nút, nhưng **không** chạy bộ nhãn B riêng cho tin bấm nút, vì nội dung câu bấm nút vẫn cho biết người học cần gì (ví dụ bôi đen slide để hỏi là `hieu_khai_niem`, nút "Vì sao mình chọn sai" là `lam_bai_quiz`).

**Cách dựng:** đọc cả 50 tin và ghi nhu cầu thô của từng tin, ví dụ "hỏi X là gì", "xin tóm tắt", "chữa câu sai", "trả lời câu Ducky hỏi", "hỏi deploy", "không biết dùng app", "bạn là ai". Sau đó gộp thành 8 nhãn. Bộ A đã đo **mức chủ động**, nên bộ B chỉ đo **nội dung nhu cầu**. Ví dụ tin "bạn là ai" ở bộ A là `ngoai_bai`, ở bộ B là `ve_chinh_AI`.

| Nhãn | Định nghĩa (1 câu) | Ví dụ 1 (mã tin) | Ví dụ 2 (mã tin) | Dễ nhầm với nhãn nào, phân biệt thế nào | Đội sản phẩm làm gì nếu nhãn này lớn |
|---|---|---|---|---|---|
| `hieu_khai_niem` | Muốn hiểu **một** khái niệm hay một đoạn cụ thể của bài: "X là gì", "X khác Y thế nào", xin ví dụ, giải thích đoạn bôi đen. | T02156 | T01114 (bấm nút bôi đen slide) | Với `tom_tat_on_tap`: hỏi **một** khái niệm thì là `hieu_khai_niem`; xin gom **cả bài / cả phần** thì là `tom_tat_on_tap`. Với `doi_chieu_hieu_biet`: nếu người học **đã nêu cách hiểu của mình** và hỏi "đúng không?" thì là đối chiếu. | Viết sẵn giải thích ngắn, kèm ví dụ ở các mốc bị hỏi nhiều (xem biểu đồ B2), rồi đo xem số câu hỏi lại có giảm không. |
| `tom_tat_on_tap` | Muốn AI **tóm tắt, tổng hợp hoặc ôn lại** cả bài, cả video hay cả một phần. | T00092 | T01213 | Với `hieu_khai_niem` (như trên). "Tóm tắt lại phân biệt LLM và agent" (T00682) vẫn là tóm tắt, vì người học xin gom lại phần đã học chứ không hỏi khái niệm mới. | Làm nút "tóm tắt bài" và thẻ ôn có sẵn. Đây là nhu cầu lặp lại nên có thể nối với Sổ hiểu bài. |
| `lam_bai_quiz` | Đang làm câu hỏi hay quiz: chữa câu sai, hỏi vì sao đáp án đúng, xin đáp án, hỏi câu nào mình làm sai. | T01497 (nút "Vì sao mình chọn sai") | T00772 | Với `doi_chieu_hieu_biet`: trả lời câu hỏi **của bạn học AI** là đối chiếu; còn hỏi về **câu quiz của app** là `lam_bai_quiz`. | Ghi lại kết quả quiz (đúng/sai) và cho xem lại câu đã sai. Hiện log **không có** sự kiện này. |
| `doi_chieu_hieu_biet` | Người học **đưa ra cách hiểu hay câu trả lời của mình** để AI xác nhận, phản biện hoặc thảo luận, gồm cả trả lời câu hỏi của bạn học AI. | T00688 | T01160 | Với `hieu_khai_niem`: "tool dùng làm gì" là `hieu_khai_niem`; "một công cụ là một hàm đúng không?" là đối chiếu, vì đã có giả thuyết của mình. Trả lời bạn học AI mà chỉ đồng ý suông ("tôi cũng cùng quan điểm", T01192) vẫn là đối chiếu; độ nông sâu đã có bộ A đo. | Đây là nhu cầu "kiến tạo". Nên để bạn học AI hỏi ngược nhiều hơn ở mốc khó, và đo tỷ lệ người học trả lời. |
| `ap_dung_mo_rong` | Muốn **áp dụng vào việc thật** (dự án, công cụ, nghề của mình) hoặc hỏi kiến thức **ngoài phạm vi bài**. | T01981 | T01333 | Với `hieu_khai_niem`: câu hỏi về khái niệm **trong bài**, dù hỏi "làm sao" (T00143 "system prompt chuẩn"), vẫn là `hieu_khai_niem`. Chỉ khi gắn với bối cảnh riêng của người học hay công cụ ngoài bài thì mới là áp dụng. | Kiểm xem AI có từ chối nhầm ("ngoài bài") không. Có thể thêm chế độ "áp dụng vào dự án của tôi". |
| `su_dung_app` | Hỏi về **app, lớp học, tài khoản, lịch học**: không biết dùng, không mở được, hôm nay học gì. | T00291 | T02086 | Với `ve_chinh_AI`: hỏi **app** chạy thế nào là `su_dung_app`; hỏi **trợ giảng** là ai, dùng model gì là `ve_chinh_AI`. | Đây là lỗi UX hoặc onboarding: cần hướng dẫn trong app, chứ không phải nâng AI. |
| `ve_chinh_AI` | Hỏi, thử hay nhận xét **chính trợ giảng**: danh tính, model, lời dặn hệ thống, chê "sai rồi", giục "trả lời đi", ra lệnh để phá. | T00356 | T00209 | Với `khac`: tin có nội dung nhắm vào AI thì là `ve_chinh_AI`; tin không đọc ra nhu cầu gì ("fsf") thì là `khac`. Câu chê "sai rồi" ngay sau một câu trả lời cũng là tín hiệu chất lượng của AI. | Đây là tín hiệu chất lượng và an toàn: theo dõi tỷ lệ "chê", và kiểm guardrail chống tiêm lệnh. |
| `khac` | Không đọc ra được nhu cầu: gõ nhầm, một chữ cụt, chào suông. | T00302 | T00824 | Chỉ dùng khi **không** gán được 7 nhãn trên. Có ngữ cảnh thì gắn theo ngữ cảnh. | Theo dõi, giữ dưới 10%. |

**Luật phân xử:**
1. Một tin một nhãn. Tin có nhiều nhu cầu thì chọn nhu cầu **chính**, tức điều người học muốn AI làm.
2. Câu bấm nút cũng gắn theo nội dung: bôi đen slide là `hieu_khai_niem`, nút "Vì sao mình chọn sai câu này?" là `lam_bai_quiz`.
3. Tin trả lời (`kieu = reply`) một bạn học AI thì mặc định là `doi_chieu_hieu_biet`, **trừ khi** người học quay sang hỏi một khái niệm (gắn `hieu_khai_niem`) hoặc nói chuyện ngoài lề với AI (gắn `ve_chinh_AI`).
4. Có `dang_lam_bai` và hỏi về câu đang làm thì gắn `lam_bai_quiz`.

**Phân bố trên 50 tin (nhóm tự gắn khi dựng bộ nhãn):** `hieu_khai_niem` 22 (44%) · `doi_chieu_hieu_biet` 10 (20%) · `tom_tat_on_tap` 4 (8%) · `lam_bai_quiz` 4 (8%) · `ve_chinh_AI` 4 (8%) · `ap_dung_mo_rong` 2 (4%) · `su_dung_app` 2 (4%) · `khac` 2 (4%).

**Nhãn "khác" chiếm 2/50 = 4%** (dưới 10%).

**Nếu `hieu_khai_niem` chiếm khoảng 40%** thì việc đáng đầu tư nhất là **chất lượng giải thích ở đúng mốc người học vướng**, chứ không phải thêm tính năng mới. Biểu đồ B2 (vị trí hỏi trong video) cho biết những mốc đó nằm ở đâu.
