document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const uploadState = document.getElementById('upload-state');
    const selectedState = document.getElementById('selected-state');
    const progressState = document.getElementById('progress-state');
    const successState = document.getElementById('success-state');

    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const selectFileBtn = document.querySelector('.select-file-btn');
    const removeFileBtn = document.getElementById('remove-file-btn');
    const convertBtn = document.getElementById('convert-btn');
    const convertAnotherBtn = document.getElementById('convert-another-btn');

    const fileNameLabel = document.getElementById('file-name');
    const fileSizeLabel = document.getElementById('file-size');
    const outputFileNameLabel = document.getElementById('output-file-name');
    const downloadLink = document.getElementById('download-link');
    const ocrCheckbox = document.getElementById('ocr-checkbox');

    const errorToast = document.getElementById('error-toast');
    const errorMessage = document.getElementById('error-message');
    const closeToastBtn = document.getElementById('close-toast-btn');

    // Progress Steps Elements
    const stepUpload = document.getElementById('step-upload');
    const stepRead = document.getElementById('step-read');
    const stepLayout = document.getElementById('step-layout');
    const stepWrite = document.getElementById('step-write');

    // Cấu hình URL của Backend API.
    // Nếu chạy cục bộ (localhost hoặc 127.0.0.1), tự động trỏ về Flask local tại cổng 5000.
    // Nếu deploy online, hãy thay thế URL dưới đây bằng URL Backend thực tế của bạn (trên Render/Railway/VPS).
    const isLocal = ['localhost', '127.0.0.1', ''].includes(window.location.hostname);
    const PROD_API_URL = 'https://chuyendoi-pdf-backend.onrender.com'; // <-- THAY THẾ URL BACKEND CỦA BẠN TẠI ĐÂY
    const API_BASE = isLocal ? 'http://127.0.0.1:5000' : PROD_API_URL;

    let selectedFile = null;
    let toastTimeout = null;

    // Trigger File Input Click on Button Click
    selectFileBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        fileInput.click();
    });

    // Make drop zone clickable to select files (if clicked outside of button)
    dropZone.addEventListener('click', () => {
        fileInput.click();
    });

    // Prevent default drag behaviors
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    // Highlight drop zone when file is dragged over it
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.add('dragover');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.remove('dragover');
        }, false);
    });

    // Handle dropped files
    dropZone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length > 0) {
            handleFileSelection(files[0]);
        }
    });

    // Handle selected files via file dialog
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelection(e.target.files[0]);
        }
    });

    // File Validation & Preparation
    function handleFileSelection(file) {
        if (!file) return;

        // Check file extension (must be pdf)
        const fileExt = file.name.split('.').pop().toLowerCase();
        if (fileExt !== 'pdf') {
            showError('Định dạng tệp không hợp lệ! Vui lòng chọn tệp tin PDF.');
            return;
        }

        // Limit size to 16MB
        const maxSize = 16 * 1024 * 1024; // 16 MB
        if (file.size > maxSize) {
            showError('Kích thước tệp quá lớn! Vui lòng tải lên tệp tin dưới 16 MB.');
            return;
        }

        selectedFile = file;
        fileNameLabel.textContent = file.name;
        fileSizeLabel.textContent = formatBytes(file.size);

        // Transition to Selected State
        transitionState('selected-state');
    }

    // Remove File Action
    removeFileBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        resetUploader();
    });

    // Convert Action
    convertBtn.addEventListener('click', () => {
        if (!selectedFile) return;
        startConversion(selectedFile);
    });

    // Cho phép trình duyệt tải xuống tự nhiên để nhận diện đúng định dạng và tên file từ header của server

    // Convert Another Action
    convertAnotherBtn.addEventListener('click', () => {
        resetUploader();
    });

    // Reset state helper
    function resetUploader() {
        selectedFile = null;
        fileInput.value = '';
        if (ocrCheckbox) ocrCheckbox.checked = false;
        downloadLink.removeAttribute('download');
        transitionState('upload-state');
        resetProgressSteps();
    }

    // State Transitioning Helper
    function transitionState(targetStateId) {
        const states = [
            { id: 'upload-state', el: uploadState },
            { id: 'selected-state', el: selectedState },
            { id: 'progress-state', el: progressState },
            { id: 'success-state', el: successState }
        ];

        states.forEach(state => {
            if (state.id === targetStateId) {
                state.el.style.display = 'block';
                // Trigger reflow for transition
                state.el.offsetHeight;
                state.el.classList.add('active');
            } else {
                state.el.classList.remove('active');
                state.el.style.display = 'none';
            }
        });
    }

    // Progress Steps Helpers
    function setStepState(stepElement, state) {
        // state can be 'inactive', 'active', 'completed'
        stepElement.classList.remove('active', 'completed');
        if (state === 'active') {
            stepElement.classList.add('active');
        } else if (state === 'completed') {
            stepElement.classList.add('completed');
        }
    }

    function resetProgressSteps() {
        setStepState(stepUpload, 'inactive');
        setStepState(stepRead, 'inactive');
        setStepState(stepLayout, 'inactive');
        setStepState(stepWrite, 'inactive');
        
        // Reset label texts
        stepUpload.querySelector('.step-label').textContent = 'Tải tệp lên server';
    }

    // Main Conversion Pipeline
    function startConversion(file) {
        transitionState('progress-state');
        resetProgressSteps();

        // 1. Activate Upload step
        setStepState(stepUpload, 'active');

        const formData = new FormData();
        formData.append('file', file);
        if (ocrCheckbox) {
            formData.append('ocr', ocrCheckbox.checked);
        }

        const xhr = new XMLHttpRequest();
        
        // Track upload progress
        xhr.upload.addEventListener('progress', (e) => {
            if (e.lengthComputable) {
                const percentComplete = Math.round((e.loaded / e.total) * 100);
                stepUpload.querySelector('.step-label').textContent = `Đang tải tệp lên server (${percentComplete}%)`;
                if (percentComplete === 100) {
                    setStepState(stepUpload, 'completed');
                    setStepState(stepRead, 'active');
                }
            }
        });

        // Simulating other steps while waiting for server response
        let currentStepTimer1 = null;
        let currentStepTimer2 = null;
        let conversionFinished = false;

        xhr.onload = function() {
            conversionFinished = true;
            clearTimeout(currentStepTimer1);
            clearTimeout(currentStepTimer2);

            if (xhr.status === 200) {
                try {
                    const response = JSON.parse(xhr.responseText);
                    if (response.success) {
                        // Mark all steps as complete immediately
                        setStepState(stepUpload, 'completed');
                        setStepState(stepRead, 'completed');
                        setStepState(stepLayout, 'completed');
                        setStepState(stepWrite, 'completed');

                        // Set up success screen
                        outputFileNameLabel.textContent = response.download_name;
                        downloadLink.href = `${API_BASE}/api/download/${response.file_id}?name=${encodeURIComponent(response.download_name)}`;
                        downloadLink.setAttribute('download', response.download_name);
                        
                        // Transition to success screen after a brief delay for visual satisfaction
                        setTimeout(() => {
                            transitionState('success-state');
                        }, 600);
                    } else {
                        handleErrorResponse(response.error || 'Lỗi chuyển đổi không xác định.');
                    }
                } catch (e) {
                    handleErrorResponse('Không thể xử lý phản hồi từ server.');
                }
            } else {
                try {
                    const response = JSON.parse(xhr.responseText);
                    handleErrorResponse(response.error || `Lỗi server (${xhr.status})`);
                } catch (e) {
                    handleErrorResponse(`Yêu cầu thất bại với mã lỗi ${xhr.status}`);
                }
            }
        };

        xhr.onerror = function() {
            conversionFinished = true;
            clearTimeout(currentStepTimer1);
            clearTimeout(currentStepTimer2);
            handleErrorResponse('Mất kết nối tới server. Vui lòng kiểm tra lại đường truyền mạng.');
        };

        // Open and Send Upload Request
        xhr.open('POST', `${API_BASE}/api/convert`, true);
        xhr.send(formData);

        // Step 2 timer (Simulated transition to Step 3 after uploading)
        // This makes the UI feel dynamic and realistic
        currentStepTimer1 = setTimeout(() => {
            if (!conversionFinished) {
                setStepState(stepRead, 'completed');
                setStepState(stepLayout, 'active');
                
                // Step 3 timer (Simulated transition to Step 4)
                currentStepTimer2 = setTimeout(() => {
                    if (!conversionFinished) {
                        setStepState(stepLayout, 'completed');
                        setStepState(stepWrite, 'active');
                    }
                }, 2000);
            }
        }, 1500);
    }

    function handleErrorResponse(msg) {
        showError(msg);
        transitionState('selected-state');
        resetProgressSteps();
    }

    // Toast Error Notifications
    function showError(message) {
        errorMessage.textContent = message;
        errorToast.classList.add('show');

        // Reset previous timeout
        if (toastTimeout) {
            clearTimeout(toastTimeout);
        }

        // Hide automatically after 5 seconds
        toastTimeout = setTimeout(() => {
            hideToast();
        }, 5000);
    }

    function hideToast() {
        errorToast.classList.remove('show');
    }

    closeToastBtn.addEventListener('click', () => {
        hideToast();
    });

    // Formatting byte size helper
    function formatBytes(bytes, decimals = 1) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
    }
});
