from flask import Blueprint, send_from_directory, current_app
from backend.app.controllers.convert_controller import convert_pdf_file, download_file_by_id

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Phục vụ file giao diện chính index.html từ frontend."""
    return send_from_directory(current_app.static_folder, 'index.html')

@main_bp.route('/api/convert', methods=['POST'])
def convert():
    """API tải tệp PDF lên và tiến hành chuyển đổi sang Word (.docx)."""
    return convert_pdf_file()

@main_bp.route('/api/download/<file_id>', methods=['GET'])
def download(file_id):
    """Endpoint tải xuống file Word đã được chuyển đổi thành công."""
    return download_file_by_id(file_id)
