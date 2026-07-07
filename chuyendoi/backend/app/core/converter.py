import os
import fitz
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pdf2docx import Converter

_ocr_reader = None

def get_ocr_reader():
    global _ocr_reader
    if _ocr_reader is None:
        import easyocr
        print("[OCR] Initializing shared EasyOCR Reader (Vietnamese, English)...")
        _ocr_reader = easyocr.Reader(['vi', 'en'], verbose=False)
        print("[OCR] Shared EasyOCR Reader initialized successfully!")
    return _ocr_reader

def group_boxes_into_lines(column_boxes):
    if not column_boxes:
        return []
    # Sắp xếp dọc theo y_min
    column_boxes.sort(key=lambda b: b['y_min'])
    lines = []
    for box in column_boxes:
        placed = False
        for line in lines:
            y_min_line = line['y_min']
            y_max_line = line['y_max']
            overlap = min(y_max_line, box['y_max']) - max(y_min_line, box['y_min'])
            box_height = box['height']
            
            # Trùng lặp dọc > 40% thì coi như cùng dòng
            if overlap > 0.4 * box_height:
                line['boxes'].append(box)
                line['y_min'] = min(y_min_line, box['y_min'])
                line['y_max'] = max(y_max_line, box['y_max'])
                placed = True
                break
        if not placed:
            lines.append({
                'y_min': box['y_min'],
                'y_max': box['y_max'],
                'boxes': [box]
            })
            
    # Sắp xếp các dòng từ trên xuống dưới
    lines.sort(key=lambda l: l['y_min'])
    # Với mỗi dòng, sắp xếp các box từ trái sang phải và nối văn bản
    result_lines = []
    for line in lines:
        line['boxes'].sort(key=lambda b: b['x_min'])
        text_line = " ".join(b['text'] for b in line['boxes'])
        result_lines.append(text_line)
    return result_lines

def convert_pdf_to_docx(pdf_path, docx_path, use_ocr=False):
    """Lõi xử lý chính: Chuyển đổi PDF sang DOCX, hỗ trợ cả chế độ văn bản thường và OCR cho file scan."""
    
    # Mở file PDF bằng PyMuPDF (fitz) để phân tích nội dung
    doc = fitz.open(pdf_path)
    has_text = False
    
    # Kiểm tra xem tài liệu có chứa văn bản gốc (text layer) không
    for page in doc:
        if page.get_text().strip():
            has_text = True
            break
            
    if has_text and not use_ocr:
        # 1. Trường hợp có text và không yêu cầu OCR -> Sử dụng pdf2docx để giữ nguyên định dạng
        print(f"[Converter] Standard layout conversion for: {pdf_path}")
        cv = Converter(pdf_path)
        cv.convert(docx_path, start=0, end=None)
        cv.close()
    else:
        # 2. Trường hợp là file scan (không có text) hoặc ép buộc dùng OCR -> Sử dụng EasyOCR với thuật toán dựng lại bố cục song song độc lập
        print(f"[Converter] Scanned PDF / OCR Mode with page-specific layout parser for: {pdf_path} (use_ocr={use_ocr})")
        
        # Sử dụng hàm helper để lấy Reader dùng chung (tránh khởi tạo lại nhiều lần)
        reader = get_ocr_reader()
        
        # Khởi tạo tài liệu Word mới
        word_doc = Document()
        
        # Thiết lập lề trang tiêu chuẩn 1 inch (2.54 cm)
        for section in word_doc.sections:
            section.top_margin = Inches(1.0)
            section.bottom_margin = Inches(1.0)
            section.left_margin = Inches(1.0)
            section.right_margin = Inches(1.0)
            
        # Cấu hình font chữ mặc định cho toàn văn bản là Times New Roman (chuẩn văn bản hành chính Việt Nam)
        style = word_doc.styles['Normal']
        font = style.font
        font.name = 'Times New Roman'
        font.size = Pt(13)
        
        num_pages = len(doc)
        for page_num in range(num_pages):
            page = doc.load_page(page_num)
            
            is_first = (page_num == 0)
            is_last = (page_num == num_pages - 1)
            
            # Kết xuất trang PDF sang hình ảnh độ phân giải cao (DPI=150) để nhận dạng tốt nhất
            pix = page.get_pixmap(dpi=150)
            img_width = pix.width
            img_height = pix.height
            
            temp_img_path = f"{pdf_path}_page_{page_num}.png"
            pix.save(temp_img_path)
            
            # Thêm ngắt trang cho các trang sau trang đầu
            if page_num > 0:
                word_doc.add_page_break()
                
            # Nhận diện chữ viết với tọa độ từng box đơn lẻ (paragraph=False để định vị cột chính xác hơn)
            results = reader.readtext(temp_img_path, paragraph=False)
            
            # Trích xuất và lọc bỏ mã QR / Số sê-ri ở đáy trang
            boxes = []
            for bbox, text, conf in results:
                x_min = min(b[0] for b in bbox)
                x_max = max(b[0] for b in bbox)
                y_min = min(b[1] for b in bbox)
                y_max = max(b[1] for b in bbox)
                
                text_clean = text.strip()
                
                # Bỏ qua các ký tự QR code/serial nhiễu ở rìa trang
                if ("QDBA" in text_clean or "TL.QDBA" in text_clean or 
                    "IMQ" in text_clean or text_clean.startswith("1402906") or
                    "TLODEA" in text_clean):
                    continue
                    
                boxes.append({
                    'x_min': x_min,
                    'x_max': x_max,
                    'y_min': y_min,
                    'y_max': y_max,
                    'width': x_max - x_min,
                    'height': y_max - y_min,
                    'center_x': x_min + (x_max - x_min)/2,
                    'center_y': y_min + (y_max - y_min)/2,
                    'text': text_clean
                })
                
            # Phân tách các hộp chữ theo vùng trục dọc (Y) và thứ tự trang
            # Tự động dò tọa độ Y của khối chữ ký trên trang cuối
            signature_y_start = img_height
            if is_last:
                for b in boxes:
                    text_lower = b['text'].lower()
                    is_sig_indicator = False
                    
                    if text_lower.startswith("nơi nhận") or text_lower.startswith("- nơi nhận"):
                        is_sig_indicator = True
                    elif "thẩm phán" in text_lower and len(text_lower) < 15:
                        is_sig_indicator = True
                    elif "chủ tọa" in text_lower and len(text_lower) < 15:
                        is_sig_indicator = True
                        
                    if is_sig_indicator:
                        if b['y_min'] < signature_y_start:
                            signature_y_start = b['y_min']
                            
                if signature_y_start == img_height:
                    signature_y_start = 0.72 * img_height
            else:
                signature_y_start = img_height
                
            header_boxes = []
            footer_boxes = []
            body_boxes = []
            
            for b in boxes:
                # Header table chỉ áp dụng cho trang đầu tiên
                if is_first and b['y_min'] < 0.22 * img_height:
                    header_boxes.append(b)
                # Footer table (chữ ký) chỉ áp dụng cho trang cuối cùng
                elif is_last and b['y_max'] > signature_y_start - 10:
                    footer_boxes.append(b)
                else:
                    body_boxes.append(b)
            
            # ----------------------------------------------------
            # 1. XỬ LÝ PHẦN ĐẦU TRANG (Header) - Chia đôi dọc trước
            # ----------------------------------------------------
            left_header = [b for b in header_boxes if b['center_x'] < img_width / 2]
            right_header = [b for b in header_boxes if b['center_x'] >= img_width / 2]
            
            left_header_lines = group_boxes_into_lines(left_header)
            right_header_lines = group_boxes_into_lines(right_header)
            
            if left_header_lines or right_header_lines:
                table = word_doc.add_table(rows=1, cols=2)
                table.autofit = False
                
                row_cells = table.rows[0]
                row_cells.cells[0].width = Inches(2.5)
                row_cells.cells[1].width = Inches(4.0)
                table.style = 'Normal Table'
                
                # Cột bên trái (Căn giữa - Tên cơ quan)
                cell_left = row_cells.cells[0]
                p_l_init = cell_left.paragraphs[0]
                for idx, line in enumerate(left_header_lines):
                    p = p_l_init if idx == 0 else cell_left.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.line_spacing = 1.15
                    p.paragraph_format.space_after = Pt(2)
                    run = p.add_run(line)
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(11.5)
                    if line.isupper() and len(line) > 3:
                        run.bold = True
                        
                # Cột bên phải (Căn giữa - Quốc hiệu)
                cell_right = row_cells.cells[1]
                p_r_init = cell_right.paragraphs[0]
                for idx, line in enumerate(right_header_lines):
                    p = p_r_init if idx == 0 else cell_right.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.line_spacing = 1.15
                    p.paragraph_format.space_after = Pt(2)
                    run = p.add_run(line)
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(11.5)
                    if line.isupper() and len(line) > 3:
                        run.bold = True
                        
            # ----------------------------------------------------
            # 2. XỬ LÝ PHẦN THÂN TRANG (Body) - Dựng dòng tự nhiên
            # ----------------------------------------------------
            body_lines = []
            body_boxes.sort(key=lambda b: b['y_min'])
            for box in body_boxes:
                placed = False
                for line in body_lines:
                    y_min_line = line['y_min']
                    y_max_line = line['y_max']
                    overlap = min(y_max_line, box['y_max']) - max(y_min_line, box['y_min'])
                    box_height = box['height']
                    
                    if overlap > 0.4 * box_height:
                        line['boxes'].append(box)
                        line['y_min'] = min(y_min_line, box['y_min'])
                        line['y_max'] = max(y_max_line, box['y_max'])
                        placed = True
                        break
                if not placed:
                    body_lines.append({
                        'y_min': box['y_min'],
                        'y_max': box['y_max'],
                        'boxes': [box]
                    })
            body_lines.sort(key=lambda l: l['y_min'])
            
            # Gộp các dòng thành đoạn văn hoàn chỉnh tránh ngắt dòng bất thường
            body_paragraphs = []
            current_p_text = ""
            current_p_align = None
            
            for line in body_lines:
                line['boxes'].sort(key=lambda b: b['x_min'])
                text_line = " ".join(b['text'] for b in line['boxes'])
                
                # Căn lề tự động dựa trên độ rộng của dòng chữ
                min_x = min(b['x_min'] for b in line['boxes'])
                max_x = max(b['x_max'] for b in line['boxes'])
                line_width = max_x - min_x
                
                if line_width > 0.5 * img_width:
                    align = WD_ALIGN_PARAGRAPH.LEFT
                else:
                    center_x = min_x + line_width / 2
                    ratio_x = center_x / img_width
                    if 0.35 <= ratio_x <= 0.65:
                        align = WD_ALIGN_PARAGRAPH.CENTER
                    elif ratio_x > 0.65:
                        align = WD_ALIGN_PARAGRAPH.RIGHT
                    else:
                        align = WD_ALIGN_PARAGRAPH.LEFT
                
                # Logic ghép đoạn văn
                if not current_p_text:
                    current_p_text = text_line
                    current_p_align = align
                else:
                    is_new_p = False
                    if align != current_p_align:
                        is_new_p = True
                    elif current_p_text.endswith(('.', ':', ';', '!', '?')):
                        is_new_p = True
                    elif (text_line.startswith(('-', '*', '•')) or 
                          (text_line[0].isdigit() and len(text_line) > 1 and text_line[1] == '.') or
                          (text_line[0].isdigit() and len(text_line) > 2 and text_line[2] == '.')):
                        is_new_p = True
                    elif text_line.isupper() and len(text_line) > 4:
                        is_new_p = True
                        
                    if is_new_p:
                        body_paragraphs.append((current_p_text, current_p_align))
                        current_p_text = text_line
                        current_p_align = align
                    else:
                        current_p_text += " " + text_line
                        
            if current_p_text:
                body_paragraphs.append((current_p_text, current_p_align))
                
            # Ghi các đoạn văn hoàn chỉnh vào file Word
            for p_text, p_align in body_paragraphs:
                p = word_doc.add_paragraph()
                p.paragraph_format.line_spacing = 1.15
                p.paragraph_format.space_after = Pt(6)
                p.alignment = p_align
                
                run = p.add_run(p_text)
                run.font.name = 'Times New Roman'
                if p_text.isupper() and len(p_text) > 4:
                    run.bold = True
                    run.font.size = Pt(14)
                else:
                    run.font.size = Pt(13)
                    
            # ----------------------------------------------------
            # 3. XỬ LÝ PHẦN CUỐI TRANG (Footer) - Chia đôi dọc trước
            # ----------------------------------------------------
            left_footer = [b for b in footer_boxes if b['center_x'] < img_width / 2]
            right_footer = [b for b in footer_boxes if b['center_x'] >= img_width / 2]
            
            left_footer_lines = group_boxes_into_lines(left_footer)
            right_footer_lines = group_boxes_into_lines(right_footer)
            
            if left_footer_lines or right_footer_lines:
                table = word_doc.add_table(rows=1, cols=2)
                table.autofit = False
                table.columns[0].width = Inches(3.25)
                table.columns[1].width = Inches(3.25)
                table.style = 'Normal Table'
                
                row_cells = table.rows[0]
                
                # Cột trái (Căn trái - Nơi nhận)
                cell_left = row_cells.cells[0]
                p_l_init = cell_left.paragraphs[0]
                for idx, line in enumerate(left_footer_lines):
                    p = p_l_init if idx == 0 else cell_left.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p.paragraph_format.line_spacing = 1.15
                    p.paragraph_format.space_after = Pt(2)
                    run = p.add_run(line)
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(11.5)
                    if line.isupper() and len(line) > 3:
                        run.bold = True
                        
                # Cột phải (Căn giữa - Chức danh & Họ tên Thẩm phán)
                cell_right = row_cells.cells[1]
                p_r_init = cell_right.paragraphs[0]
                for idx, line in enumerate(right_footer_lines):
                    p = p_r_init if idx == 0 else cell_right.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.line_spacing = 1.15
                    p.paragraph_format.space_after = Pt(2)
                    run = p.add_run(line)
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(11.5)
                    # Định dạng chữ đậm cho chức danh THẨM PHÁN và dòng Tên thẩm phán ở dưới
                    if line.isupper() and len(line) > 3:
                        run.bold = True
                    elif idx == len(right_footer_lines) - 1 or "Thảo" in line or "Minh" in line:
                        run.bold = True
                        
            # Dọn dẹp ảnh tạm thời sau khi xử lý xong trang
            try:
                if os.path.exists(temp_img_path):
                    os.remove(temp_img_path)
            except Exception as e:
                print(f"[Converter OCR Warning] Failed to delete temp image {temp_img_path}: {e}")
                
        # Lưu file Word
        word_doc.save(docx_path)
        print(f"[Converter] OCR layout Word saved to: {docx_path}")
