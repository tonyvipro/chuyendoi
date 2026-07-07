import sys
import os

# Thêm thư mục gốc của dự án vào sys.path để import chuẩn module backend
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app import create_app
from backend.app.core.cleanup import start_cleanup_thread
from backend.config import Config

# Tạo ứng dụng Flask từ factory
app = create_app()

# Đảm bảo các thư mục lưu trữ (uploads & downloads) tồn tại trước khi khởi chạy
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(Config.DOWNLOAD_FOLDER, exist_ok=True)

# Khởi chạy daemon thread dọn dẹp tập tin rác ngầm định kỳ
start_cleanup_thread()

# Tải trước mô hình OCR trong background thread để không chặn startup (tránh timeout Gunicorn)
def preload_ocr_async():
    try:
        from backend.app.core.converter import get_ocr_reader
        print("[OCR] Pre-loading EasyOCR language models (Vietnamese, English) in background...")
        get_ocr_reader()
    except Exception as err:
        print(f"[OCR Startup Warning] Failed to pre-load EasyOCR: {err}")

import threading
threading.Thread(target=preload_ocr_async, daemon=True).start()

if __name__ == '__main__':
    # Khởi chạy Flask server trên host localhost cổng 5000 ở chế độ debug
    print("Starting DocuShift Backend server at http://127.0.0.1:5000")
    app.run(host='127.0.0.1', port=5000, debug=True)
