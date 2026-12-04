# Chặng 1 · Hiểu sản phẩm

## Bản đồ dấu vết (Bước 1)

Đi lại đường của một người học trong app, rồi tìm dấu vết tương ứng trong data. Cột cuối ghi rõ dấu vết đó **không** nói được gì, vì đây là chỗ dễ đo sai nhất.

| Bước bạn làm | File và sự kiện | Cột quan trọng | Dấu vết này nói được gì, không nói được gì |
|---|---|---|---|
| Mở app, đăng nhập | `02_app_sessions` · `logged_in`, `session_started`, `view_opened` | `ma_hv`, `thoi_diem_vn`, `man_hinh`, `thiet_bi` | **Nói được:** người đó có vào app, lúc nào, trên thiết bị gì. **Không nói được:** người đó có học gì không. Mở app rồi để đó vẫn ghi `session_started`. Cũng có người có chat hoặc xem video mà không có phiên mới trong ngày (90 người chỉ có 1 phiên nhưng hoạt động ≥2 ngày), nên "người hoạt động" phải gộp nhiều nguồn. |
| Mở một video bài học | `04_video_events` · `video_opened` | `video`, `ngay_hoc`, `mo_tu_giay` | **Nói được:** người học chọn bài nào, mở ngày nào so với ngày học chính thức. **Không nói được:** có xem không. 44% cặp người×video đã mở mà chưa phát giây nào. |
| Xem, tua, xem lại | `04_video_events` · `video_segments_flushed`, `video_seeked` | `cac_doan_da_xem`, `ly_do_ghi`, `toc_do_phat`, `tua_tu_giay`, `tua_den_giay`, `tua_qua_cau_hoi` | **Nói được:** đoạn nào thật sự được phát, có tua qua câu hỏi popup không. **Không nói được:** người học có nhìn màn hình không. Cộng thẳng các đoạn sẽ đếm trùng phần xem lại (941 cặp vượt 100%). Khi kéo thanh tua, app vẫn ghi "đã phát" (một người "phát" 292 giây video trong 12 giây thực), nên phải hợp đoạn và chặn theo thời gian thực. |
| Xem tới cuối video | `04_video_events` · `video_ended` | `video`, `thoi_diem_vn` | **Nói được:** trình phát chạm tới cuối. **Không nói được:** đã xem hết. 95 cặp có `video_ended` nhưng phát chưa tới 90% (30 cặp chỉ tua vào 10% cuối). 152 cặp phát ≥90% mà không có `video_ended`. |
| Bôi đen slide hoặc gõ câu hỏi cho trợ giảng AI | `05_tutor_chat` · `kenh = video_question`, `kieu = question / mention` | `cau_hoc_vien_viet`, `vi_tri_trong_video_giay`, `agent_duoc_goi`, `dang_lam_bai`, `do_tre_ms` | **Nói được:** hỏi gì, ở giây thứ mấy của video, AI trả lời gì, nhanh hay chậm (trung vị 2.4 giây). **Không nói được:** câu đó là tự nghĩ hay bấm nút. 34% tin bắt đầu bằng câu mẫu của nút ("Giải thích giúp mình đoạn này trong bài giảng: …"), thêm 8% là chép nguyên câu gợi ý của slide. Phải tách ra trước khi nói "người học chủ động hỏi". |
| Bạn học AI (Ducky…) hỏi ngược, mình trả lời | `06_ai_classmate_messages` (AI nói) → `05_tutor_chat` · `kieu = reply` | `loi_ai_ma`, `dang_tra_loi_loi_ai_ma`, `loi_ai_dang_duoc_tra_loi` | **Nói được:** AI có chủ động hỏi không, người học có trả lời không (40/584 = 6.8% người hoạt động từng trả lời). **Không nói được:** người học có đọc lời AI hay không, nếu họ không trả lời. File 06 chỉ là AI nói, nên không dùng để đếm người hoạt động. |
| Làm câu hỏi popup trong video, bấm "Vì sao mình chọn sai" | `04_video_events` · `tua_qua_cau_hoi`; `05_tutor_chat` · `dang_lam_bai` | `tua_qua_cau_hoi`, `dang_lam_bai` | **Nói được:** có người tua qua câu hỏi, có người hỏi AI vì sao sai. **Không nói được:** người học trả lời **đúng hay sai**. Log không ghi kết quả câu hỏi popup. Đây là dấu vết thiếu quan trọng nhất để nói "hiểu bài". |
| Mở Sổ hiểu bài, viết ý chính, nhờ Snoop nhận xét, viết lại | `08_notebook_events` · `so_hieu_bai_opened`, `so_hieu_bai_reviewed`, `so_hieu_bai_nghe_lai`, `so_hieu_bai_on_tap_*`; `07_notebook_entries` | `lan_nho_nhan_xet`, `so_y_da_viet`, `che_do`, `so_lan_nho_nhan_xet` | **Nói được:** ai mở sổ, ai viết, viết lại mấy lần sau nhận xét (đây là dấu vết gần "hiểu bài" nhất mà data có). **Không nói được:** ý viết lại có tốt hơn không, nếu không đọc nội dung. Sổ chỉ có từ 17/11, nên mẫu số phải là người hoạt động từ 17/11. |
| Hồ sơ người học | `01_learners` | `nhom_lop`, `khoa`, `ngay_tao_tai_khoan` | **Nói được:** lớp nào, ngày tạo tài khoản. Nhóm `dev`, `labcoach-k3` và `(không ghi)` là tài khoản nội bộ hoặc thử. **Không nói được:** tài khoản UAT hay red-team nằm lẫn trong lớp thật; phải nhìn hành vi mới thấy (xem N1 ở Chặng 2). |

**Câu hỏi Snoop và câu trả lời** (ảnh chụp): ![](./img/snoop-1.png)

**Câu hỏi tự gõ** (An): nhờ Snoop giải thích phần "chi phí mỗi việc thành công", đặc biệt là công thức.
**Snoop trả lời:** đi thẳng vào công thức. **Tử số** = tổng mọi chi phí hệ thống phải trả (token của mọi lần chạy và chạy lại, thời gian người duyệt, thời gian người làm lại). **Mẫu số** = chỉ những việc xong kiểm chứng được (ticket đúng chính sách, không bị mở lại). Kèm ví dụ LogiX ra 0,087 đô / ticket.

**Câu trả lời đó có giúp bạn hiểu không, vì sao:** **Có**, giúp hiểu rõ bản chất công thức, nhưng có một lỗi số liệu cần soi lại.
- **Điểm tốt:** trả lời đúng trọng tâm. Tách rạch ròi tử số (gom đủ chi phí ẩn như chạy lại, người duyệt và người sửa) với mẫu số (chỉ đếm đầu ra đạt chuẩn, để không tính ảo). Có ví dụ cụ thể nên dễ hình dung cách áp dụng.
- **Điểm chưa ổn:** ví dụ ghi "token 12 lần chạy × 0,011 đô = 13,2 đô", nhưng 12 × 0,011 = 0,132 đô. Tổng 61,2 đô và kết quả 0,087 đô (61,2 / 700) lại khớp với **1.200** lần chạy, nên lỗi nằm ở một chữ số trong bước trung gian. Con số này cũng hợp lý hơn với 700 ticket xong. Người học không nhẩm lại sẽ dễ rối hoặc tin nhầm.
- **Liên hệ với việc đo:** log chỉ cho biết Snoop có trả lời và trả lời nhanh hay chậm (`do_tre_ms`), không cho biết câu trả lời **đúng** hay sai. Muốn đo chất lượng câu trả lời phải đọc nội dung, như phần chấm 5 câu trả lời ở Chặng 4.

## Core Action Card (Bước 2)

**Core job của người học:** Học xong bài trước buổi lớp sao cho **tự giải thích lại được** ý chính, chứ không chỉ "đã xem".

| | Core action (ai · làm gì · với cái gì · thế nào là xong) | Core value event | Vì sao không phải chỉ là thao tác |
|---|---|---|---|
| Cả Preclass | Người học · học bài của ngày học · bằng video, trợ giảng AI và sổ · **xong** khi xem hết video và tự nói lại hoặc tự hỏi được ít nhất một ý của bài trong cùng tuần | Trong một tuần, người học xem hết ≥1 video **và** có ≥1 tin tự viết cho AI hoặc ≥1 ý trong Sổ hiểu bài (đây là North Star ở Chặng 2) | Mở app hay mở video chỉ là thao tác. Giá trị chỉ có khi người học vừa tiếp nhận (xem hết) vừa xử lý lại kiến thức (tự hỏi, tự viết). |
| Xem video | Người học · xem · một video bài học · **xong** khi đã phát ≥90% độ dài, tính hợp đoạn và không tính phần phát nhanh hơn 2× thời gian thực | Một cặp người×video được xem hết (40.4% cặp đã mở) | `video_opened` hay `video_ended` đều có thể xảy ra mà người học không xem (tua thẳng tới cuối). Chỉ phần thời lượng thật sự được phát mới là tiếp nhận nội dung. |
| Trợ giảng AI | Người học · tự hỏi hoặc tự trả lời · trợ giảng / bạn học AI về đoạn đang học · **xong** khi có một tin **tự gõ** (không phải câu mẫu của nút, không chép câu gợi ý) và nhận được câu trả lời đúng bài | Một tin tự viết có nội dung bài học, được AI trả lời không bị từ chối nhầm | Bấm nút "Giải thích phần này" chỉ là một cú click: người học không phải nghĩ ra câu hỏi. Theo bộ nhãn ICAP, tin tự viết mới cho thấy mức chủ động hoặc kiến tạo. |
| Sổ hiểu bài | Người học · viết lại ý chính bằng lời mình · trong Sổ hiểu bài · **xong** khi đã viết một ý, nhờ Snoop nhận xét và **viết lại** sau nhận xét | Một ý được viết lại sau nhận xét (29/83 = 34.9% ý có nhận xét) | Mở sổ (109 người) khác xa viết (21 người). Viết lại sau nhận xét là dấu hiệu người học đang tự sửa cách hiểu, gần với "hiểu bài" nhất trong data. |

## Kết luận nhịp (Bước 3)

> Với người học Preclass, core action (xem hết video và tự hỏi hoặc tự viết về bài) thường xảy ra **khoảng 1–2 ngày mỗi tuần, dồn vào ngày học chính thức hoặc trễ 1–2 ngày**, vì app mở khoá một ngày học mới mỗi ngày làm việc theo lịch lớp và người học xem bài quanh giờ lên lớp. Vì vậy nhịp đo hợp là **theo tuần** (người hoạt động tuần, quay lại tuần kế tiếp), **không phải theo ngày**.

**Quan sát từ `02_app_sessions.csv` (và các nguồn hoạt động khác, cửa sổ chung 07/10–30/11):**

- **Lịch mở khoá theo ngày học.** Khoá AI20K Level 3-4 bắt đầu 09/11; mỗi ngày làm việc mở một ngày học mới. Biểu đồ `out/rhythm_dayN_vs_date.png` có một đường chéo rõ: nội dung ngày N được mở chủ yếu vào đúng ngày của nó. 40% lượt mở nội dung ngày N rơi đúng ngày chính, 32% trễ hơn 1 ngày.
- **Mỗi người chỉ hoạt động vài ngày một tuần.** Số ngày hoạt động trên mỗi người×tuần có trung vị 1, trung bình 1.84. Quay lại sau đúng 1 ngày chỉ 36.1% (210/582), nhưng quay lại ở tuần kế tiếp là 42.8% (227/530). Nếu đo theo ngày, sản phẩm trông như "rơi rụng" dù người học vẫn theo đúng lịch.
- **Giờ cao điểm là giờ học.** Đỉnh là 9 giờ sáng thứ Hai, trong giờ lên lớp; cuối tuần chỉ chiếm 17% hoạt động (`out/rhythm_weekday_hour.png`).
- **Số người mở bài giảm dần theo ngày học.** 466 người mở nội dung ngày học 1, còn khoảng 40–60 người ở ngày 10–15. Đây là dạng giảm của một khoá học, không phải của app dùng hằng ngày.
- **Lớp 3A/3B có nhịp khác.** Họ dùng app dồn trong 13–16/10 rồi gần như dừng. Vì thế mọi so sánh trước/sau phải tách theo lớp, và cửa sổ chung bắt đầu từ 07/10.
