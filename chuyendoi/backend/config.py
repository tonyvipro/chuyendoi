import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    # Kích thước tệp tải lên tối đa (16 Megabytes)
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    
    # Định dạng file cho phép
    ALLOWED_EXTENSIONS = {'pdf'}
    
    # Thư mục lưu trữ trong backend/storage
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'storage', 'uploads')
    DOWNLOAD_FOLDER = os.path.join(BASE_DIR, 'storage', 'downloads')
    
    # Cấu hình dọn dẹp file cũ
    CLEANUP_CUTOFF_SECONDS = 1800  # 30 phút
    CLEANUP_INTERVAL_SECONDS = 60   # Dọn dẹp lại sau mỗi 60 giây
