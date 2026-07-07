import os
import uuid
from flask import request, jsonify, send_file, current_app
from werkzeug.utils import secure_filename
from backend.app.core.converter import convert_pdf_to_docx
from backend.config import Config

def allowed_file(filename):
    """Kiểm tra tệp tin có định dạng PDF hay không dựa trên cấu hình."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def convert_pdf_file():
    """Xử lý yêu cầu tải lên file PDF và chuyển đổi sang Word."""
    if 'file' not in request.files:
        return jsonify({'error': 'Không tìm thấy tệp tải lên trong yêu cầu.'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'Tên tệp không hợp lệ.'}), 400
        
    if not allowed_file(file.filename):
        return jsonify({'error': 'Chỉ chấp nhận định dạng tệp tin .pdf.'}), 400
        
    try:
        # Nhận tham số cấu hình OCR (mặc định là false)
        use_ocr = request.form.get('ocr', 'false').lower() == 'true'
        
        # Tạo ID duy nhất cho lượt chuyển đổi này
        file_id = str(uuid.uuid4())
        
        # Đường dẫn lưu PDF tạm thời
        pdf_filename = f"{file_id}.pdf"
        pdf_path = os.path.join(Config.UPLOAD_FOLDER, pdf_filename)
        file.save(pdf_path)
        
        # Đường dẫn lưu Word (.docx) đầu ra
        docx_filename = f"{file_id}.docx"
        docx_path = os.path.join(Config.DOWNLOAD_FOLDER, docx_filename)
        
        # Lấy tên gốc của tệp tin để làm tên tải xuống
        original_filename = secure_filename(file.filename)
        if original_filename.lower().endswith('.pdf'):
            download_name = original_filename[:-4] + '.docx'
        else:
            download_name = original_filename + '.docx'
            
        print(f"[Converter] Starting conversion for {original_filename} ({file_id}), use_ocr={use_ocr}")
        
        # Gọi bộ lõi converter xử lý
        convert_pdf_to_docx(pdf_path, docx_path, use_ocr=use_ocr)
        
        print(f"[Converter] Successfully converted {original_filename} -> {download_name}")
        
        # Trả về mã file_id và tên tải xuống cho client
        return jsonify({
            'success': True,
            'file_id': file_id,
            'download_name': download_name
        })
        
    except Exception as e:
        print(f"[Converter Error] Error during conversion: {e}")
        return jsonify({'error': f'Hệ thống gặp lỗi trong quá trình chuyển đổi: {str(e)}'}), 500

def download_file_by_id(file_id):
    """Xử lý yêu cầu tải xuống tệp tin đã chuyển đổi dựa vào file_id."""
    docx_filename = f"{file_id}.docx"
    docx_path = os.path.join(Config.DOWNLOAD_FOLDER, docx_filename)
    
    if not os.path.exists(docx_path):
        return jsonify({'error': 'Tệp tin không tồn tại hoặc đã bị xóa tự động.'}), 404
        
    download_name = request.args.get('name', 'document.docx')
    if not download_name.lower().endswith('.docx'):
        download_name += '.docx'
        
    response = send_file(
        docx_path,
        as_attachment=True,
        download_name=download_name,
        mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    )
    # Đảm bảo tiêu đề Content-Disposition chứa tên tệp trong ngoặc kép
    response.headers['Content-Disposition'] = f'attachment; filename="{download_name}"'
    return response
