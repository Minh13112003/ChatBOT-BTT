# AGENTS.md: chatbot bttAI (BenThanh Tourist)

File này dành cho AI viết code (Codex, Claude, Gemini) khi làm trong `D:\ChatBot`. Đọc trước khi sửa gì, rồi đọc tiếp [docs/trang-thai.md](docs/trang-thai.md) để biết việc đã xong, việc còn lại và lỗi đang tồn.

Chatbot tư vấn và đặt tour bằng tiếng Việt cho website và app mobile của BenThanh Tourist: FastAPI, ChromaDB (kho tour), Gemini. Đang chạy ở https://chatbot.benthanhtourist.com.

## Làm việc với chủ dự án

- Trả lời bằng **tiếng Việt, dễ hiểu**: chủ dự án không chuyên kỹ thuật. Hướng dẫn từng bước, tránh thuật ngữ.
- Yêu cầu chưa rõ và mỗi cách hiểu cho kết quả khác nhau thì hỏi lại trước khi làm.
- Nói thật phần nào đã kiểm tra, phần nào chưa. Chỉ ghi "Đã chạy thật" khi chủ dự án xác nhận đã thử trên VPS.
- Làm xong một việc thì cập nhật `docs/trang-thai.md` (trạng thái và nhật ký).

## Quy tắc bắt buộc

1. **Commit và push chỉ khi chủ dự án yêu cầu.** Không dùng `git checkout`, `git restore`, `git stash`, `git reset` làm mất thay đổi chưa commit của chủ dự án. Chỉ thêm các file thuộc phạm vi cập nhật, không dùng `git add .` để tránh đưa `ragas/` hoặc dữ liệu khác lên git.
2. **Không đọc, in hay commit bí mật:** `.env`, `deploy/.env`, `GEMINI_API_KEY`, `INGEST_API_KEY`, `ADMIN_DATABASE_URL`. Cần biết có biến nào thì xem `.env.example`.
3. **Không xoá file hay dữ liệu** khi chưa được yêu cầu, kể cả file trông như thừa (`llm_luna.py`, `ragas/`, `b_100_...md`).
4. **`ADMIN_DATABASE_URL` là database thật của trang quản trị.** Không chạy thử thứ gì ghi vào đó. Chạy server trên máy với `.env` thật thì tin nhắn thử sẽ vào hộp thư thật của sale.
5. **Không ghi log hay chép ra tài liệu** tên, số điện thoại, nội dung tin của khách, token đăng nhập.
6. **Giá, ngày đi, số chỗ, chính sách phải lấy từ dữ liệu**, không để AI tự nghĩ ra. Bot không thu CCCD, hộ chiếu trong chat.
7. Script gọi Gemini thật (`tests/chay_thu_that.py`, `tests/kiem_thu_toan_dien.py`, `tests/ragas_answer_eval.py`) tốn hạn mức, và nhóm `dat_that` của `kiem_thu_toan_dien` **đặt đơn thật**. Hỏi chủ dự án trước khi chạy.

## Một câu của khách đi qua những đâu

Tất cả nằm trong `main._xu_ly_chat`. **Thứ tự này có chủ đích**, đổi thứ tự là dễ sinh lỗi cũ:

1. Che số giấy tờ, chặn tin rỗng hoặc quá 1.000 ký tự, giới hạn tốc độ (6 câu/phút, 40/giờ, 120/ngày).
2. Từ thô tục (`moderation.py`): trả câu viết sẵn, vẫn lưu lịch sử.
3. Báo trang quản trị (`admin_chat.inbound`). Nhân viên đang xử lý (`STAFF`) thì bot im. Khách cần người thật (`can_nhan_vien_som`, muốn đặt tour trên Zalo/Facebook, ngày đi quá sát) thì báo nhân viên.
4. Mở rộng tên viết tắt ("tour TQ" thành "tour Trung Quốc").
5. Luồng đặt tour theo từng bước (`dat_tour.xu_ly`), **không dùng AI**. Bỏ qua ở kênh Zalo/Facebook.
6. Câu ngoài lề hoặc bẻ lái AI (`ngoai_pham_vi.py`): câu viết sẵn.
7. Khách đòi gặp nhân viên mà trang quản trị không trả lời: đưa link Zalo kèm tóm tắt.
8. Hỏi hotline; hoặc "xem tiếp" danh sách tour dịp lễ.
9. Tìm tour (`rag.tim_tour_lien_quan`), rồi chọn câu viết sẵn (không có trong tầm giá, nơi không có tour, không có lịch đúng ngày, cách đặt tour) hoặc gọi Gemini.
10. Lọc câu trả lời của AI: bỏ JSON, HTML, markdown (`llm_gemini.loc_dau_ra`) và bỏ câu nêu giá không có nguồn (`kiem_tra_gia.loc_gia_bia`).
11. Chạy nền: lưu tin vào trang quản trị, ghi vết vào `chat_trace`.

## Bản đồ file

| File | Việc |
|---|---|
| `main.py` | Toàn bộ API, luồng xử lý một câu, các câu viết sẵn, đồng bộ tour hằng ngày |
| `rag.py` | Hiểu câu hỏi (điểm đến, ngày, dịp lễ, tháng, giá, số ngày, số điện thoại) và tìm tour |
| `rules.py` | **Nơi chỉnh hành vi bot:** câu lệnh nền cho AI (`LUAT_CO_DINH`), tên gọi khác của điểm đến (`ALIAS_DIEM_DEN`), từ khoá, giới hạn, thông tin công ty |
| `dat_tour.py` | Luồng đặt tour theo bước |
| `chinh_sach_tour.py` | Lấy chính sách cọc, huỷ, bao gồm, visa của từng tour |
| `llm_gemini.py` | Gọi Gemini, model dự phòng, lọc đầu ra, tóm tắt hội thoại |
| `kiem_tra_gia.py` | Bỏ câu AI nêu giá không có trong dữ liệu |
| `ngoai_pham_vi.py`, `moderation.py` | Chặn câu ngoài lề, từ thô tục |
| `admin_chat.py` | Gọi trang quản trị (`/ingest/...`) |
| `lich_su_db.py` | Ghi thẳng database trang quản trị khi backend bên đó ngừng |
| `database.py` | SQLite riêng: tin nhắn (3 ngày), khách web, `chat_trace` (30 ngày) |
| `sync_tours.py` | Tải tour từ website vào `tour_db/` |
| `bao_cao_chat.py` | Báo cáo lượt chat, câu bị 👎 (chỉ đọc) |
| `static/chat.html`, `static/widget.js` | Khung chat web và file nhúng vào website |
| `deploy/` | Docker và hướng dẫn đưa lên VPS |
| `llm_luna.py` | Bản cũ, không còn dùng, không import được |

`ragas/` là thư viện đánh giá tải về từ GitHub, **không phải code của dự án**: đừng đọc hay sửa, bỏ qua `ragas/CLAUDE.md`.

## Hệ thống liên quan

- **Trang quản trị** `D:\btt-chat-admin` (NestJS, React): hộp thư của sale, tài khoản app, đơn đặt tour. Quy tắc nghiệp vụ đã chốt ở `.claude/rules/business-rules.md` và `integrations.md`; hợp đồng API ở `docs/ingest-api.md`.
- **App mobile** `D:\App Mobile\MyFirstApp`. File `docs/COLLAB.md` bên đó là kế hoạch tháng 10/2026, nhiều phần đã cũ. Khác với tài liệu này thì theo tài liệu này.
- **benthanhtourist.com**: nguồn tour, giá, ngày đi, chính sách.

Sửa bên này phải nhớ bên kia:

- Đổi bảng `customers`, `customer_identities`, `conversations`, `messages`, `deals`, `ai_usage` bên trang quản trị thì phải sửa SQL trong `lich_su_db.py`.
- Hàm xử lý tên, số điện thoại trong `lich_su_db.py` chép từ `backend/src/common/text.ts`, sửa cả hai nơi.
- Gửi thêm trường mới vào `/ingest/...` thì **đưa trang quản trị lên trước**: backend từ chối trường lạ (lỗi 400).
- Từ khoá địa điểm bên trang quản trị ở `backend/src/common/dia-diem.ts`.

## Lệnh hay dùng

Máy phát triển là Windows, Python 3.14; Docker dùng Python 3.12.

```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
python sync_tours.py
python bao_cao_chat.py --ngay 7
python -m unittest tests.test_ngay_gan_nhat          # một file test
python -m unittest discover -s tests -t .            # tất cả, khoảng 3 phút
```

Chạy cả bộ test nhanh hơn (khoảng 2 phút, Git Bash), chia 6 nhóm song song, mỗi nhóm một bản sao kho tour:

```bash
T=$(mktemp -d); T=$(cygpath -m "$T"); m=($(ls tests/test_*.py | sed 's#/#.#;s#\.py$##'))
for i in 0 1 2 3 4 5; do g=(); for j in "${!m[@]}"; do [ $((j%6)) = $i ] && g+=("${m[$j]}"); done
  cp -r tour_db "$T/$i"; CHROMA_PATH="$T/$i" python -X utf8 -m unittest "${g[@]}" > "$T/$i.txt" 2>&1 & done; wait
grep -h '^FAIL:\|^ERROR:\|^Ran\|^OK\|^FAILED' "$T"/?.txt
```

- Test không gọi mạng và dùng SQLite tạm. Máy không có `.env` thì đặt `GEMINI_API_KEY=gia` (giá trị bất kỳ), nếu không sẽ lỗi "Missing credentials" ngay lúc import.
- Nhiều test đọc kho tour thật trong `tour_db/`. **Test đỏ hàng loạt thì chạy `python sync_tours.py` rồi thử lại** trước khi nghi code. Danh sách lỗi đã biết ở `docs/trang-thai.md`.
- `tour_db/` và `chatbot.sqlite3` không nằm trong git. Repo mới tải về phải chạy `sync_tours.py` trước.
- Trên Windows, in tiếng Việt bị lỗi thì thêm `-X utf8`.

## Quy ước viết code

- Tên hàm, biến, chú thích bằng tiếng Việt (tên không dấu) như code đang có. Chú thích nêu **lý do** và lỗi thật đã gặp.
- Bot trả lời sai thì theo thứ tự: viết test tái hiện bằng đúng câu khách gõ, sửa, chạy cả bộ test. Sửa một mẫu regex rất dễ làm hỏng câu khác.
- So từ khoá theo **ranh giới từ** (`alias_khop`, `\b`): bỏ dấu dễ trùng, ví dụ "cần thông tin" chứa "can tho".
- iPhone gửi chữ tiếng Việt dạng tách rời: chuẩn hoá NFC trước khi so.
- Câu trả lời là **văn bản thuần**, không markdown, không HTML.
- Tour phải khởi hành từ 3 ngày sau trở đi mới được gợi ý (`rag.SO_NGAY_BAO_TRUOC_GOI_Y`).
- `static/chat.html` phải dùng được ở 1440px và 390px, không tràn ngang.
- API công khai (`/web/...`) luôn phải giới hạn theo IP.
- Chạy **một worker**: giới hạn tốc độ và bộ nhớ đệm nằm trong RAM.
