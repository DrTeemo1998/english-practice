# Trạm Luyện Viết Tiếng Anh — 10.000 Câu Thực Hành

Ứng dụng web luyện dịch Việt → Anh: xem câu tiếng Việt, gõ lại câu tiếng Anh
theo từng từ, kiểm tra đúng/sai, nghe phát âm, ôn lại "câu hay sai" và theo
dõi chuỗi ngày học (streak). Mục **📕 Từ điển A–Z** tổng hợp
toàn bộ 297 từ và các cụm từ hay gặp trong 10.000 câu, sắp xếp theo
chữ cái đầu (A, B, C…) với thanh chữ cái để nhảy nhanh tới từng nhóm,
kèm nghĩa tiếng Việt, số lần xuất hiện, câu ví dụ, tìm kiếm và nghe
phát âm từng từ. Mỗi từ còn có từ loại và mục **Chia từ & khi nào dùng**:
bảng dạng chia đầy đủ (do/does/doing/did/done, số ít/số nhiều, so sánh
hơn/nhất…) kèm trường hợp dùng từng dạng, tra được cả theo dạng chia
(bản Markdown: [VOCABULARY.md](VOCABULARY.md)). Mục
**📖 Ngữ pháp CEFR** tổng hợp toàn bộ ngữ pháp theo khung tham chiếu
châu Âu CEFR (chuẩn quốc tế) từ A1 đến C1: công thức, cách dùng, câu ví
dụ, lưu ý lỗi thường gặp, lọc theo cấp độ và tìm kiếm; chủ điểm nào có
trong 10.000 câu được đánh dấu riêng (bản Markdown: [GRAMMAR.md](GRAMMAR.md)).
App còn có chế độ **🇨🇳 Tiếng Trung** song song: cùng 10.000 câu ở dạng
chữ giản thể + pinyin (gõ pinyin không dấu thanh hoặc gõ thẳng chữ Hán
đều được chấm), phát âm zh-CN, tiến độ lưu riêng, **từ điển 204 từ xếp
theo pinyin kèm cấp HSK** và **72 chủ điểm ngữ pháp HSK 1–6 (12 chủ điểm mỗi cấp)**
(bản Markdown: [CHINESE.md](CHINESE.md)). Tiến độ lưu
ngay trên thiết bị bằng `localStorage`, không cần tài khoản, không gửi dữ liệu đi đâu.

Đây là một **PWA** (Progressive Web App): cài lên màn hình chính iPhone như
một app thật, mở toàn màn hình và dùng được ngoại tuyến sau lần mở đầu tiên
có mạng.

## Dùng trên iPhone (tạo shortcut ở màn hình chính)

1. Mở link GitHub Pages của repo này bằng **Safari** trên iPhone.
2. Chạm nút **Chia sẻ** (hình vuông có mũi tên lên).
3. Chọn **Thêm vào Màn hình chính** (Add to Home Screen) → **Thêm**.
4. Từ nay chạm biểu tượng **Luyện Viết EN** ở màn hình chính để học, giống
   một ứng dụng bình thường.

> Lưu ý: tiến độ học lưu riêng trên từng thiết bị/trình duyệt. Mở bằng
> Safari và mở từ biểu tượng màn hình chính dùng chung một kho lưu trữ trên
> iOS; đổi máy thì tiến độ không tự chuyển theo.

## Đưa lên GitHub Pages (miễn phí)

1. Tạo một repository mới trên GitHub (ví dụ `english-practice`), để chế độ
   **Public** nếu muốn mã nguồn mở.
2. Đẩy toàn bộ thư mục này lên nhánh `main`:

   ```bash
   git init
   git add .
   git commit -m "Trạm Luyện Viết Tiếng Anh PWA"
   git branch -M main
   git remote add origin https://github.com/<tên-của-bạn>/english-practice.git
   git push -u origin main
   ```

3. Vào repo → **Settings → Pages** → mục **Build and deployment**, chọn
   **Source: GitHub Actions**. Workflow có sẵn trong
   `.github/workflows/pages.yml` sẽ tự triển khai mỗi lần push lên `main`.
4. Sau khoảng 1 phút, app có tại
   `https://<tên-của-bạn>.github.io/english-practice/`.

> Ghi chú về file ảnh: ảnh PNG trong repo được lưu dạng văn bản base64
> (`*.png.b64`) và workflow GitHub Pages tự giải mã lại thành PNG khi triển
> khai, nên trang web thật vẫn có đầy đủ biểu tượng và linh vật.

## Chạy thử trên máy tính

Service worker chỉ hoạt động qua `https://` hoặc `localhost`, nên hãy chạy
một máy chủ tĩnh thay vì mở file trực tiếp:

```bash
for f in assets/*.png.b64 icons/*.png.b64; do base64 -d "$f" > "${f%.b64}"; done
python3 -m http.server 8000
# mở http://localhost:8000
```

## Cấu trúc

| File | Vai trò |
| --- | --- |
| `index.html` | Toàn bộ giao diện, logic và 10.000 câu luyện tập |
| `VOCABULARY.md` | Từ điển A–Z theo chữ cái đầu, kèm dạng chia (tạo tự động) |
| `GRAMMAR.md` | Ngữ pháp CEFR A1–C1 (tạo tự động) |
| `tools/build_grammar.py` | Tạo lại `GRAMMAR.md` từ `index.html` |
| `CHINESE.md` | Từ điển tiếng Trung theo pinyin & ngữ pháp HSK (tạo tự động) |
| `tools/build_chinese.py` | Tạo lại `CHINESE.md` từ `index.html` |
| `tools/build_vocabulary.py` | Tạo lại `VOCABULARY.md` từ `index.html` |
| `manifest.webmanifest` | Khai báo PWA (tên app, biểu tượng, màu nền) |
| `sw.js` | Service worker: bộ nhớ đệm ngoại tuyến |
| `assets/mascot.png` | Linh vật |
| `icons/` | Biểu tượng màn hình chính (192/512/maskable/Apple) |
| `.github/workflows/pages.yml` | Tự động triển khai GitHub Pages |

Khi sửa `index.html` hoặc tài sản, hãy tăng `CACHE_VERSION` trong `sw.js`
để điện thoại nhận bản mới.

## Ghi chú kỹ thuật

- Giao diện dùng Tailwind CSS qua CDN và font Inter/Lora từ Google Fonts;
  cả hai được service worker lưu đệm sau lần tải đầu tiên nên các lần mở
  sau vẫn chạy ngoại tuyến.
- Phát âm dùng Web Speech API (`speechSynthesis`) của trình duyệt.
- Không có máy chủ, không có khóa API, không thu thập dữ liệu.

## Giấy phép

MIT — xem [LICENSE](LICENSE). Tailwind CSS và các font thuộc giấy phép của
chủ sở hữu tương ứng.
