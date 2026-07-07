import os
from flask import Flask
from flask_cors import CORS
from backend.config import Config

def create_app():
    # Tìm đường dẫn đến thư mục frontend (ở cùng cấp với backend)
    # File hiện tại: workspace/backend/app/__init__.py
    # Thư mục cha 3 cấp là workspace/
    base_dir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    frontend_dir = os.path.join(base_dir, 'frontend')
    
    app = Flask(
        __name__,
        static_folder=frontend_dir,
        static_url_path=''
    )
    
    # Thiết lập cấu hình giới hạn dung lượng tải lên
    app.config['MAX_CONTENT_LENGTH'] = Config.MAX_CONTENT_LENGTH
    
    # Kích hoạt CORS hỗ trợ đa nguồn
    CORS(app)
    
    # Đăng ký Blueprints định tuyến
    from backend.app.routes import main_bp
    app.register_blueprint(main_bp)
    
    return app
