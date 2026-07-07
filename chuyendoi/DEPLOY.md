# Hướng Dẫn Deploy (Triển Khai) Lên Internet

Tài liệu này hướng dẫn bạn cách triển khai tách biệt **Frontend** và **Backend** của dự án lên các dịch vụ hosting đám mây miễn phí (hoặc giá rẻ) để chạy online.

---

## Chuẩn bị
1. Bạn cần đưa toàn bộ mã nguồn dự án lên một kho lưu trữ **GitHub** (chế độ Public hoặc Private đều được).
2. Tạo tài khoản miễn phí trên [Render](https://render.com/) (cho Backend) và [Vercel](https://vercel.com/) (cho Frontend).

---

## Bước 1: Deploy Backend lên Render.com
Render là nền tảng đám mây rất tốt để chạy các dịch vụ Python/Flask.

1. Đăng nhập vào [Render Dashboard](https://dashboard.render.com/).
2. Chọn **New +** -> **Web Service**.
3. Kết nối với tài khoản GitHub của bạn và chọn kho lưu trữ chứa dự án này.
4. Cấu hình các thông số như sau:
   * **Name:** `chuyendoi-pdf-backend` (hoặc tên tùy chọn của bạn).
   * **Region:** Chọn khu vực gần bạn nhất (ví dụ: `Singapore` hoặc `Oregon`).
   * **Branch:** `main` (hoặc branch chính của bạn).
   * **Root Directory:** Để trống (chúng ta sẽ chạy từ thư mục gốc của repository để giữ nguyên cấu trúc import `backend.`).
   * **Runtime:** `Python 3` (hoặc phiên bản Python hiện tại).
   * **Build Command:**
     ```bash
     pip install -r backend/requirements.txt
     ```
   * **Start Command:**
     ```bash
     gunicorn backend.run:app
     ```
5. Cuộn xuống phần **Instance Type**:
   * Chọn gói **Free** (hoặc gói Starter $7/tháng nếu bạn muốn chạy OCR mượt mà hơn vì thư viện `easyocr` khá nặng và cần RAM lớn).
6. Click **Create Web Service**.

> [!NOTE]
> * Sau khi quá trình build hoàn tất, Render sẽ cung cấp cho bạn một đường dẫn URL Backend dạng: `https://chuyendoi-pdf-backend.onrender.com`.
> * Với gói **Free** của Render, nếu không có yêu cầu nào trong 15 phút, server sẽ tự động "ngủ". Lượt truy cập đầu tiên sau khi ngủ sẽ mất khoảng 50 giây để khởi động lại.

---

## Bước 2: Cập nhật URL Backend ở Frontend
Bây giờ bạn cần trỏ Frontend đến URL của Backend vừa tạo trên Render.

1. Mở file [app.js](file:///c:/wamp64/www/chuyendoi/frontend/js/app.js) trong dự án của bạn.
2. Tìm đến dòng có nội dung `const PROD_API_URL = '...';` (khoảng dòng 34).
3. Thay thế giá trị đó bằng URL Render của bạn:
   ```javascript
   const PROD_API_URL = 'https://chuyendoi-pdf-backend.onrender.com'; // <-- Thay bằng URL của bạn
   ```
4. Lưu file, commit và push thay đổi này lên GitHub repository của bạn.

---

## Bước 3: Deploy Frontend lên Vercel.com
Vercel là dịch vụ lưu trữ frontend tĩnh hàng đầu hiện nay, tải trang cực nhanh và hoàn toàn miễn phí.

1. Đăng nhập vào [Vercel](https://vercel.com/).
2. Chọn **Add New...** -> **Project**.
3. Chọn kho lưu trữ GitHub chứa dự án của bạn và nhấn **Import**.
4. Cấu hình thông số dự án:
   * **Framework Preset:** Chọn **Other** (do đây là HTML/CSS/JS thuần).
   * **Root Directory:** Chọn thư mục `frontend` (bấm nút Edit, chọn thư mục `frontend` và nhấn **Continue**). Việc này giúp Vercel biết chỉ cần chạy web từ thư mục này.
   * Các phần Build and Development Settings để mặc định.
5. Nhấn **Deploy**.

Sau khi chạy xong (khoảng 30 giây), Vercel sẽ cấp cho bạn một URL của trang web (ví dụ: `https://chuyendoi-pdf-frontend.vercel.app`). Bạn có thể truy cập vào URL này để sử dụng công cụ chuyển đổi của mình!

---

## Các lưu ý quan trọng về bảo mật & hiệu năng

* **CORS (Cross-Origin Resource Sharing):** Backend Flask đã được tích hợp sẵn cấu hình CORS mở, cho phép tên miền Frontend từ Vercel gọi API tới thoải mái mà không lo bị chặn bảo mật trình duyệt.
* **Hạn chế bộ nhớ của EasyOCR:** Thư viện `easyocr` (phục vụ tính năng OCR) yêu cầu cấu hình RAM lớn. Trên gói **Free** của Render (thường giới hạn 512MB RAM), nếu bạn thực hiện OCR file quá nặng hoặc nhiều trang cùng lúc, tiến trình có thể bị hệ thống tự động tắt (Out of Memory).
  * **Giải pháp khắc phục:** Nếu chỉ có nhu cầu chuyển đổi PDF dạng text thông thường, hãy tắt tính năng OCR trên giao diện web để hệ thống xử lý nhanh và tiết kiệm tài nguyên nhất.
