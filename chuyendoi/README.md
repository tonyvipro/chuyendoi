# DocuShift - PDF to Word Converter

DocuShift là một ứng dụng web chuyển đổi tệp tin PDF sang định dạng Word (.docx) chuyên nghiệp, giữ nguyên định dạng văn bản, hình ảnh và bố cục bảng biểu với độ chính xác cao nhất.

Hệ thống được thiết kế theo cấu trúc phân tầng rõ ràng, tách biệt giữa giao diện người dùng (Frontend) và lô-gíc xử lý (Backend).

## Cấu Trúc Dự Án

```
pdf-converter-project/
│
├── frontend/                       # Giao diện người dùng (Client-side)
│   ├── css/
│   │   └── style.css               # Tùy chỉnh giao diện & hiệu ứng
│   ├── js/
│   │   └── app.js                  # Xử lý bắt sự kiện file, gọi API lên Backend
│   └── index.html                  # Giao diện chính của ứng dụng
│
├── backend/                        # Xử lý logic và chuyển đổi file (Server-side - Port 5000)
│   ├── app/
│   │   ├── __init__.py             # Khởi tạo Flask App, cấu hình CORS và Static
│   │   ├── routes.py               # Các API định tuyến (Upload, Convert, Download)
│   │   ├── controllers/
│   │   │   └── convert_controller.py # Kiểm tra dữ liệu đầu vào & điều hướng luồng API
│   │   └── core/
│   │       ├── converter.py        # Bộ lõi chuyển đổi chính (sử dụng pdf2docx)
│   │       └── cleanup.py          # Luồng dọn dẹp file tạm chạy ngầm định kỳ
│   │
│   ├── storage/                    # Thư mục quản lý tập tin tạm thời
│   │   ├── uploads/                # File .pdf tải lên của người dùng (tên mã hóa UUID)
│   │   └── downloads/              # File .docx sau khi chuyển đổi xong
│   │
│   ├── config.py                   # Cấu hình dung lượng file tối đa, thời gian dọn dẹp...
│   ├── requirements.txt            # Khai báo các thư viện Python cần thiết
│   └── run.py                      # Điểm chạy khởi chạy ứng dụng Flask
│
└── README.md                       # Hướng dẫn cài đặt và vận hành hệ thống
```

## Yêu Cầu Hệ Thống

- Python 3.8 trở lên
- Trình quản lý thư viện Python `pip`

## Hướng Dẫn Cài Đặt & Khởi Chạy

### 1. Cài đặt các thư viện phụ thuộc

Mở Terminal tại thư mục của dự án và chạy lệnh sau để cài đặt các thư viện được khai báo trong `backend/requirements.txt`:

```bash
pip install -r backend/requirements.txt
```

### 2. Khởi chạy máy chủ Backend

Sau khi cài đặt xong, hãy chạy file `run.py` bằng Python:

```bash
python backend/run.py
```

Hệ thống sẽ tự động:
1. Tạo các thư mục lưu trữ tạm thời (`backend/storage/uploads` và `backend/storage/downloads`).
2. Kích hoạt luồng chạy ngầm để tự động dọn dẹp các tệp tin cũ sau mỗi 30 phút.
3. Chạy máy chủ web cục bộ tại địa chỉ: **`http://127.0.0.1:5000`**.

### 3. Kiểm tra ứng dụng

Mở trình duyệt bất kỳ và truy cập địa chỉ: [http://127.0.0.1:5000](http://127.0.0.1:5000) để sử dụng giao diện chuyển đổi PDF sang Word chuyên nghiệp của DocuShift.
