import os
import time
import threading
from backend.config import Config

def cleanup_temp_files():
    """Hàm chạy ngầm định kỳ kiểm tra và xóa các tệp tin tạm đã cũ."""
    while True:
        try:
            now = time.time()
            cutoff = now - Config.CLEANUP_CUTOFF_SECONDS
            
            # Quét và dọn dẹp thư mục uploads
            if os.path.exists(Config.UPLOAD_FOLDER):
                for filename in os.listdir(Config.UPLOAD_FOLDER):
                    filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
                    if os.path.isfile(filepath):
                        if os.path.getmtime(filepath) < cutoff:
                            try:
                                os.remove(filepath)
                                print(f"[Cleanup] Deleted old upload file: {filename}")
                            except Exception as e:
                                print(f"[Cleanup] Error deleting upload file {filename}: {e}")
                            
            # Quét và dọn dẹp thư mục downloads
            if os.path.exists(Config.DOWNLOAD_FOLDER):
                for filename in os.listdir(Config.DOWNLOAD_FOLDER):
                    filepath = os.path.join(Config.DOWNLOAD_FOLDER, filename)
                    if os.path.isfile(filepath):
                        if os.path.getmtime(filepath) < cutoff:
                            try:
                                os.remove(filepath)
                                print(f"[Cleanup] Deleted old download file: {filename}")
                            except Exception as e:
                                print(f"[Cleanup] Error deleting download file {filename}: {e}")
        except Exception as err:
            print(f"[Cleanup Error] {err}")
            
        time.sleep(Config.CLEANUP_INTERVAL_SECONDS)

def start_cleanup_thread():
    """Khởi chạy daemon thread dọn dẹp tập tin tạm chạy ngầm."""
    cleanup_thread = threading.Thread(target=cleanup_temp_files, daemon=True)
    cleanup_thread.start()
