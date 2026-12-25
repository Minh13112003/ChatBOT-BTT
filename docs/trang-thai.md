# Trạng thái chatbot bttAI

Cập nhật lần cuối: 21/12/2026. Tổng hợp từ code, lịch sử git, bộ test và nhật ký bên trang quản trị (`D:\btt-chat-admin\docs\trang-thai-tinh-nang.md`).

## Tóm tắt

- **Trên VPS** (https://chatbot.benthanhtourist.com): đang hoạt động. Khung chat web trùng với commit `0bd1ff1` (02/12/2026), kiểm tra ngày 21/12. Phần máy chủ không xem trực tiếp được phiên bản.
- **Bản cập nhật 21/12/2026, chưa lên VPS:** gồm đợt sửa 17/12 và các thay đổi đặt tour, lưu ý, ngôn ngữ và lịch sử thao tác trên web/app.
- **Zalo và Facebook: bot chưa tự trả lời.** Code đã có cách nói riêng cho hai kênh này nhưng chưa có đường nào gọi tới.
- Test: 754 trong lần chạy toàn bộ gần nhất (3 lỗi đã biết, 13 bỏ qua); đã kiểm tra thêm các bài test mới sau đó.

## Đã làm được

Cột "Mức": **Chạy thật** là chủ dự án đã xác nhận trên VPS. **Đã lên VPS** là có trong commit `0bd1ff1` nhưng chưa có xác nhận riêng cho tính năng đó. **Chỉ test** là mới chạy bằng test hoặc thử trên máy.

| Nhóm | Tính năng | Mức | File |
|---|---|---|---|
| Kênh | Khung chat web dạng bong bóng, nhúng bằng 1 dòng `widget.js`; xin tên và số điện thoại trước khi tư vấn | Chạy thật (khung chat, 26/11) | `static/` |
| Kênh | API cho app: đăng nhập bằng token, chat, xoá lịch sử | Chỉ test với trang quản trị mới | `main.py` |
| Tư vấn | Tìm tour theo điểm đến, giá, tháng, số ngày, dịp lễ, trong/ngoài nước, tour biển, tour độc lạ, so sánh hai nơi | Đã lên VPS | `rag.py` |
| Tư vấn | Hiểu gõ không dấu, viết tắt (TLan, HQuoc, "đi PQ"), câu nối tiếp ("rẻ hơn nữa") | Đã lên VPS | `rag.py`, `rules.py` |
| Tư vấn | Không có tour đúng yêu cầu thì nói rõ và gợi ý tour gần nhất, không gọi AI | Đã lên VPS | `main.py` |
| Tư vấn | Chính sách cọc, huỷ, bao gồm, tip, visa lấy đúng theo từng tour | Đã lên VPS | `chinh_sach_tour.py` |
| Đặt tour | App: đặt ngay trong chat, tạo đơn ở trang quản trị | Chỉ test | `dat_tour.py` |
| Đặt tour | Web: ghi nhận yêu cầu, sale gọi lại; thẻ tour có nút "Đặt tour này", "Tư vấn thêm" | Đã lên VPS | `dat_tour.py`, `chat.html` |
| Đặt tour | Hỏi sang tour khác khi đang đặt dở: chọn tư vấn tiếp, đặt tiếp hoặc huỷ | Đã lên VPS | `dat_tour.py` |
| Nhân viên | Mọi tin vào hộp thư trang quản trị; nhân viên nhận thì bot im; bot đọc được tin nhân viên | Đã lên VPS | `admin_chat.py` |
| Nhân viên | Tự báo nhân viên: đòi gặp người, đoàn đông, vé lẻ, ngày đi quá sát, mục chưa có dữ liệu (ăn chay, trả góp...) | Đã lên VPS | `rag.can_nhan_vien_som` |
| Nhân viên | Trang quản trị ngừng thì ghi thẳng database, không mất tin | Đã lên VPS | `lich_su_db.py` |
| Nhân viên | Khách gửi ảnh, PDF; web hiện tin nhân viên sửa, thu hồi, thả biểu cảm | Đã lên VPS | `main.py`, `chat.html` |
| An toàn | Chặn câu ngoài lề, thô tục, bẻ lái AI; bỏ câu AI bịa giá; che CCCD, hộ chiếu | Đã lên VPS | `ngoai_pham_vi.py`, `moderation.py`, `kiem_tra_gia.py` |
| An toàn | Giới hạn tốc độ theo khách và theo IP; chỉ website của công ty nhúng được | Đã lên VPS | `main.py` |
| Theo dõi | Nút 👍/👎, ghi vết từng lượt, báo cáo | Đã lên VPS | `database.py`, `bao_cao_chat.py` |
| Vận hành | Docker; tự đồng bộ tour lúc 3 giờ sáng | Đã lên VPS | `deploy/`, `sync_tours.py` |

## Đợt sửa 17/12/2026, trong bản cập nhật 21/12

Sửa sau khi chấm 206 câu hỏi thật trên Zalo/Facebook. Số câu "Tốt": trước khi sửa 68/206, sau khi sửa **132/206** (sale thật: 126/206). Điểm do AI chấm nên chỉ để tham khảo.

File thay đổi: `llm_gemini.py`, `main.py`, `moderation.py`, `rag.py`, `rules.py`, 3 file test, và file mới `tests/test_ngay_gan_nhat.py`.

- Nơi khách hỏi không có lịch đúng ngày: nêu **lịch gần nhất** của nơi đó kèm giá, và tour nơi khác đi cùng thời gian (chủ dự án yêu cầu).
- Hiểu "tháng 1 + 2", "Tết Tây lẫn Tết Ta", "mùng 2 Tết", "tour Cam" (Campuchia), "Sing".
- Zalo/Facebook: xưng "em", trả lời ngắn như sale.
- Thêm lịch Tết 2027, 2028 và giờ làm việc trung tâm khách lẻ.
- Hết các lỗi: "cần thông tin" bị hiểu là Cần Thơ; "ngu dem" (ngủ đêm) bị chặn; "giảm 2 triệu" và "3đ" (3 đêm) bị hiểu là ngân sách; lộ dữ liệu JSON; khách gửi số mà bot trả danh sách hotline.

Đợt này được gộp cùng các thay đổi 21/12 theo yêu cầu commit và push của chủ dự án. Bước tiếp theo là lên VPS theo mục "Cập nhật bản mới" trong [deploy/HUONG-DAN-DEPLOY.md](../deploy/HUONG-DAN-DEPLOY.md).

## Sửa lỗi hỏi tour khác giữa chừng (21/12/2026, chưa lên VPS)

- Khi khách hỏi tìm tour mới như “có tour đi triều tiên kpo”, luồng đặt tour chuyển câu hỏi sang luồng tư vấn trước khi đọc ngày và số người của đơn đang dở (`dat_tour.py`).
- Nếu nơi khách hỏi chưa có tour, bot vẫn trả lời theo dữ liệu và hiện 3 lựa chọn tư vấn tiếp, đặt tiếp tour cũ hoặc huỷ (`main.py`). Khách đang tư vấn bình thường được trả lời tour mới ngay.
- Thêm 4 test cho app và web. Đã tái hiện lỗi trước khi sửa, kiểm tra nhóm đặt tour 205 test (200 đạt, 5 bỏ qua) và 2 test web mới đều đạt. Dữ liệu kho trên máy xác nhận không có tour Triều Tiên tại thời điểm kiểm tra. Toàn bộ 746 test: 687 đạt, 49 bỏ qua, 10 lỗi đã ghi nhận trước đó. Đồng bộ kho mới (68 tour, 202 lượt) vào thư mục tạm và chạy lại 24 test (10 test lỗi và 14 test liên quan): 22 đạt, chỉ còn 2 lỗi test ngày Tết Dương lịch đã nêu bên dưới. Chưa lên VPS.

## Form số khách, lưu ý, ngôn ngữ và tin bấm nút (21/12/2026, chưa lên VPS)

- Chủ dự án chốt: nút nhanh 1–3 người (mặc định người lớn), tùy chọn người lớn/trẻ em (trẻ em bỏ trống = 0), ô lưu ý không bắt buộc sau mọi lựa chọn. Nếu có em bé sơ sinh ghi trong lưu ý, nhân viên xác nhận số khách và giá lại; chatbot tạm tính theo số khách khai báo. Luồng nhập chữ cũ còn dùng được.
- Web, app RN và Zalo Mini App cùng gửi `action.id = sl:<người lớn>,<trẻ em>,0` và `action.note` (tuỳ chọn, tối đa 300 ký tự). Lưu ý hiện trong bảng tóm tắt, tin khách ở trang quản trị; không phát sinh trường mới trong API quản trị.
- Nút hợp lệ được ghi qua `/ingest/history` sẵn có dưới dạng tin CUSTOMER trước tin BOT; thao tác hết hạn không ghi. Web nhận `ma_tin` để gắn biểu cảm. Không cần đổi bảng hoặc API NestJS của trang quản trị.
- `ngon_ngu.py` nhận diện Việt/Anh và duy trì ngôn ngữ qua câu ngắn/nút bấm. “hi” trả lời Việt trước, Anh sau. Gemini nhận yêu cầu trả lời theo ngôn ngữ, tra tour theo điều kiện đã chuyển sang từ khoá Việt; mẫu đặt tour và câu viết sẵn được dịch cố định. Tên tour chính thức, ngày, giá lấy từ dữ liệu.
- Kiểm thử trình duyệt web với dữ liệu giả ở 390px và 1440px: tùy chọn để trống trẻ em, ghi lưu ý, lựa chọn nhanh bỏ qua lưu ý, payload và độ rộng form đều đạt. TypeScript app RN và Zalo Mini App đã đạt. Chưa kiểm thử Gemini hoặc các API đặt tour thật, chưa triển khai VPS hoặc phát hành app mới.
- Chạy toàn bộ 754 test với kho mới trong thư mục tạm: 738 đạt, 13 bỏ qua, 3 lỗi đã biết (alias Đồng Tháp và 2 bài test ngày Tết Dương lịch). Các bài test bổ sung kiểm tra tiền VND tiếng Anh có nguồn, ngày tháng tiếng Anh, điểm đến không mở bán và test liên quan đều đạt (76 test, sau đó 8 test). Bộ lọc giá hiểu thêm cách viết VND tiếng Anh. Lời chào “hi” lưu theo `/history` để mẫu chào tự động không át lời chào song ngữ, nhưng nếu nhân viên đang xử lý thì chỉ lưu tin khách.
- Trình tự triển khai: cập nhật chatbot trước (cả backend và `static/chat.html`); sau đó phát hành lại app RN và Mini App. Trang quản trị dùng `/ingest/history` đã có. Kiểm tra bằng quy trình đặt thử đến bảng tóm tắt, đối chiếu các lựa chọn và lưu ý trong hộp thư quản trị, sau đó thử “hi” và câu hỏi tiếng Anh/Việt.

## Kết quả test ngày 21/12/2026

| Kho tour | Kết quả 742 test |
|---|---|
| `tour_db/` trên máy (đồng bộ cuối tháng 11, còn 6 lượt tour trong nước) | 10 lỗi |
| Kho mới đồng bộ 21/12 (68 tour, 202 lượt), thử ở thư mục tạm | **3 lỗi** |

8 trong 10 lỗi biến mất khi dùng kho mới, nên việc đầu tiên khi tiếp quản là chạy `python sync_tours.py`. Ba lỗi còn lại:

1. `test_tour_gan_dung`: `test_cau_cua_chu_du_an_giu_dip_tet_noi_so_ngay` và `test_khong_neu_diem_den_thi_giu_it_nhat_mot_dieu_kien`. **Lỗi của test, không phải của bot:** tour giả `TQ_7` khởi hành "10 ngày sau hôm nay" nên cuối tháng 12 rơi vào Tết Dương lịch. Đổi `TQ_7` thành 25 ngày thì đạt cả 15 test (đã thử), nhưng cách này vẫn phụ thuộc ngày chạy; nên cố định "hôm nay" trong test.
2. `test_du_lieu_tour.test_ten_goi_khac_cua_khach` với "đồng tháp": website mới có tour riêng ghi điểm đến là Đồng Tháp, còn `ALIAS_DIEM_DEN` trong `rules.py` vẫn đổi "đồng tháp" thành "Cần Thơ". Lỗi chỉ xuất hiện với kho mới. Cần xem lại dòng này sao cho khách hỏi Đồng Tháp thấy cả tour riêng lẫn tour Miền Tây có ghé.

## Lỗi và hạn chế đã biết

**Tìm ra khi rà soát 21/12:**

- **Không lọc được thể loại tour** ("Tour of the Year", "Tour cao cấp", "MICE", "Du lịch xanh"). `sync_tours.lay_the_loai_theo_ten` gọi `/api/v1/tours` của backend cũ, còn `NESTJS_BASE_URL` nay trỏ về trang quản trị, nơi địa chỉ này đòi đăng nhập (trả 401). Kho trên máy và kho mới đều có 0 tour mang thể loại. Cần nguồn thể loại khác; phải hỏi chủ dự án.
- Khách web và khách app quá tải AI cùng nhận câu "Trợ lý đang bận"; chưa có cảnh báo tự động khi Gemini lỗi nhiều, phải tự chạy `bao_cao_chat.py`.

**Từ các lần đánh giá trước. Chưa kiểm lại với code hiện tại, hãy tái hiện trước khi sửa:**

- "Đà Lạt 2N1Đ từ SG" ra tour Đắk Nông.
- "Mua Gift Voucher" từng bị coi là địa danh. Từ 25/11 mục này báo nhân viên, nhiều khả năng đã hết.
- "Tôi chuyển cọc 2 ngày rồi mà chưa ai gọi lại": chỉ xin mã đơn, không báo nhân viên.
- "Hoá đơn VAT cho công ty" bị trả câu dành cho đoàn đông.
- Thẻ tour lạc đề khi khách chỉ cảm ơn, hoặc hỏi chính sách mà không nêu nơi đến.
- Khách chỉ nhắn "tư vấn giúp" khi tên tour nằm ở tin trước; khách viết "1/2" nhưng ý là mùng 1.
- AI đôi khi hứa việc hệ thống không làm ("đã cập nhật vào hệ thống").

**Cần chủ dự án cung cấp nội dung:** tour có ghé điểm mua sắm không, khách sạn cách trung tâm bao xa, giới hạn tuổi, khách từng rớt visa, phụ thu khách nước ngoài, giờ làm việc các văn phòng khác.

**Cần chủ dự án xác nhận:** "từ 12 tuổi tính như người lớn"; các số 0823 260 110 (vé máy bay), 0971 963 676 (đoàn trong nước), 0919 696 894 (đoàn quốc tế) còn đúng không.

**Hẹn cập nhật:** ngày Tết Âm, Trung thu, Giỗ Tổ ghi cứng đến năm 2028 trong `rag.py` (`_MUNG_1_TET_AM`, `_TRUNG_THU`, `_GIO_TO`) và lịch Tết trong `rules.py`.

## Việc chưa làm

| Việc | Ghi chú |
|---|---|
| Bot tự trả lời trên Zalo, Facebook | **Chờ chủ dự án quyết định.** Webhook ở trang quản trị nhận tin nhưng chưa gọi chatbot. Chatbot cũng chưa có API cho hai kênh này: `main._xu_ly_chat` nhận `kenh="ZALO"` hoặc `"FACEBOOK"` nhưng chưa route nào truyền vào. Cần làm cả hai repo |
| App mobile hiện và gửi ảnh, hiện tin sửa, thu hồi, biểu cảm | API đã có (`/chat/updates?tep=1`, `changes`, `/chat/attachment`), app chưa làm |
| Zalo Mini App chuyển sang tài khoản mới | Chưa chuyển |
| Thông báo khi khách đã đóng khung chat | Mở lại mới thấy tin nhân viên |
| Tạo booking thật trên benthanhtourist.com khi sale chốt | Để sau, cần tài liệu API của website |
| Thống kê tour được bấm nhiều | Có bảng và hàm trong `database.py` nhưng chưa ai gọi |

## Quyết định chủ dự án đã chốt

- Chỉ dùng Gemini (12/10/2026).
- Trẻ em 2 đến 11 tuổi 80%, em bé dưới 2 tuổi 40% giá người lớn (16/11). Bỏ bước chọn thân nhân.
- Chỉ gợi ý tour khởi hành từ 3 ngày sau; ngày gần hơn thì báo nhân viên (19 và 20/11).
- Zalo/Facebook: bot tư vấn nhưng không đặt tour, khách muốn đặt thì báo sale (19/11).
- Đang đặt tour X mà hỏi tour Y: đưa 3 lựa chọn (23/11).
- Mục chưa có dữ liệu thì báo nhân viên; chặn câu ngoài lề trước khi gọi AI (25/11).
- Không nói "chưa có thông tin", thay bằng câu mời liên hệ hotline hoặc nhắn "Gặp nhân viên" (02/12). Riêng Zalo/Facebook thì xin số điện thoại (17/12).
- Không có lịch đúng ngày thì nêu lịch gần nhất và tour nơi khác cùng thời gian (17/12).

## Tài liệu khác

| Tài liệu | Nội dung |
|---|---|
| [README.md](../README.md) | Cài đặt, API, cách nhúng, danh sách test |
| [deploy/HUONG-DAN-DEPLOY.md](../deploy/HUONG-DAN-DEPLOY.md) | Đưa lên VPS |
| `D:\btt-chat-admin\docs\ingest-api.md` | API giữa chatbot và trang quản trị |
| `D:\btt-chat-admin\docs\danh-gia-chatbot-160-cau.md` | Đánh giá 160 câu (23/11) |
| `D:\btt-chat-admin\docs\thu-chatbot-voi-tin-zalo.md` | Thử với tin Zalo thật. **Có nội dung khách nhắn, không chép ra ngoài** |
| `b_100_c_u_h_i_...md` | 100 câu hỏi mẫu của chủ dự án |
| `tests/ket_qua_*.md` | Kết quả chạy thật tháng 10 và 11/2026, đã cũ |

## Nhật ký

- 12/10/2026: tách backend, chỉ dùng Gemini, xác thực token, lịch sử 3 ngày.
- 16/11: đọc hồ sơ và đặt tour qua trang quản trị thay backend cũ.
- 18 đến 20/11: thử với khách Zalo thật, báo nhân viên sớm, quy tắc 3 ngày.
- 23 đến 25/11: đánh giá 160 câu, chính sách theo từng tour, chặn câu ngoài lề, khung chat dạng bong bóng.
- 26/11: chạy trên VPS; nút trên từng thẻ tour; tên viết tắt; tin sửa, thu hồi, biểu cảm.
- 02/12: chặn AI bịa giá và câu bẻ lái, ghi vết, nút 👍/👎.
- 17/12: chấm 206 câu Zalo/Facebook, sửa cách hiểu ngày tháng, lịch gần nhất (trong bản cập nhật 21/12).
- 21/12: viết `AGENTS.md` và file này, sửa README cho khớp code. Không đổi code chatbot.

- 21/12: sửa lỗi hỏi tour khác khi đang đặt/sửa đơn, thêm test cho app và web (trong bản cập nhật 21/12).

- 21/12: bổ sung form số khách, lưu ý, Việt/Anh và lưu tin bấm nút về hộp thư quản trị (trong bản cập nhật 21/12).

- 21/12: VPS build Docker lỗi khi ChromaDB gọi `Tokenizer.enable_truncation`. Khóa thêm `tokenizers==0.23.2` trong `deploy/constraints.txt` để dùng API tương thích với ChromaDB 1.5.9. Cần build lại trên VPS để kiểm tra.

- 21/12: sửa lỗi khách hỏi Triều Tiên nhưng nhận tour Nhật, Châu Âu và Đà Nẵng. Nhận tên điểm đến gõ thiếu dấu và cách gọi “tour Triều”; xét điểm đến mới không có tour trước khi kế thừa lịch sử. Mở rộng “tour nhat” theo ngữ cảnh để chỉ lọc Nhật Bản, không nhầm với “tour re nhat”. Nếu điểm đến chưa có tour và khách không yêu cầu thời gian cụ thể, trả câu viết sẵn hỏi khách có muốn xem điểm đến khác không, không tự kèm thẻ tour khác. Kiểm tra kho mới (202 lượt): mọi cách viết Triều Tiên đều trả 0 thẻ, Nhật chỉ trả 4 tour Nhật, Đà Nẵng chỉ trả tour Đà Nẵng. 760 test toàn bộ: 744 đạt, 13 bỏ qua, 3 lỗi cũ Đồng Tháp/Tết Dương lịch. Chạy lại các test hồi quy sau khi bổ sung “tour nhat” đều đạt. Chưa kiểm chứng trên VPS.

- 24/12: test chatbot thật bằng Playwright rồi sửa: "tour đầu tiên / thứ hai / tour đó" và nút "Tư vấn thêm" lấy đúng thẻ khách chỉ (`dat_tour.tour_khach_chi`); câu nối tiếp tìm cả theo tên tour (tour Tết Trung Quốc có điểm đến ghi "Thượng Hải"); câu hỏi mở "Tết này đi đâu" không giữ điểm đến cũ; "Cầu Đất" không còn bị hiểu là "đặt"; hỏi địa chỉ / hotline "công ty mình" không báo nhân viên; hỏi phí huỷ, giá bao gồm ngay sau khi xem tour thì trả lời theo tour đang bàn; "đặt tiếp" hiện lại bảng tóm tắt; từ chối số điện thoại giả; nhãn "Khởi hành gần nhất" chỉ dùng khi đúng; tắt `/docs`, mở tên miền gốc vào thẳng khung chat; Esc đóng khung, gợi ý tự thu gọn. Test: `tests/test_loi_test_that_24_12.py`; 774 test đạt với kho tour mới. Đã thử bằng trình duyệt trên máy với Gemini thật, không nối trang quản trị. Chưa đưa lên VPS.

- 25/12: test 18 kịch bản trên link thật rồi sửa (chưa chạy thật trên VPS). Không có migration.
  - Đặt tour bằng chữ: "ngày đầu tiên" không còn chọn nhầm tour (danh sách nút lưu ở `lua_chon`); số người nói sớm được nhớ (`khach_truoc`); sửa số người ngay ở bảng tóm tắt; "đặt tiếp" về bảng tóm tắt.
  - Ngân sách cả nhóm được chia theo người (`rag.so_nguoi_chia_ngan_sach`, trẻ em 80%); "dưới 10 triệu cho 4 người" vẫn hiểu là giá mỗi người.
  - Vùng theo tên tour (`rules.VUNG_THEO_TEN`: Tây Bắc, Đông Bắc, Trung Đông...); hỏi địa danh cụ thể (Hạ Long, Sapa, Đà Lạt) chỉ ra tour có tên đó; loại nhiều nơi "không phải A và B".
  - Hỏi tiếp về tour đang xem ("khách sạn mấy sao", "giá sao"), so sánh hai tour theo thứ tự, "tour gần giống".
  - Không kèm thẻ tour cho ngày không có thật, chê giá, câu ngoài lề. Web không nhắc app / Voucher. Ảnh lỗi không để lại khung vỡ.
  - Trần token trả lời 1.500 lên 4.000: phần suy luận ẩn ăn hết trần cũ làm câu trả lời cụt và chậm.
  - Test ở `tests/test_loi_test_that_25_12.py`.
