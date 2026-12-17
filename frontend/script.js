// ===== 全局变量 =====
let uploadedFiles = [];
let uploadedFileDataUrls = []; // 存储图片的 base64 数据
let detectionResults = [];
let backendOnline = false;

// ===== API 配置 =====
// 通过 http(s) 访问时使用同源相对路径（任何端口都能工作）
// 直接双击打开本地 html 文件（file://）时回退到默认端口
const API_BASE_URL = window.location.protocol.startsWith('http')
    ? '/api'
    : 'http://localhost:5050/api';

// ===== DOM元素 =====
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const uploadPreview = document.getElementById('uploadPreview');
const previewGrid = document.getElementById('previewGrid');
const detectBtn = document.getElementById('detectBtn');
const confidenceSlider = document.getElementById('confidenceSlider');
const iouSlider = document.getElementById('iouSlider');
const confidenceValue = document.getElementById('confidenceValue');
const iouValue = document.getElementById('iouValue');

// ===== 初始化 =====
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    initializeSliders();
    checkBackendHealth();
    initGallery();
});

// ===== 检查后端健康状态 =====
async function checkBackendHealth() {
    const statusPill = document.getElementById('backendStatus');
    const setStatus = (state, text) => {
        if (!statusPill) return;
        statusPill.classList.remove('online', 'offline');
        if (state) statusPill.classList.add(state);
        const label = statusPill.querySelector('.status-text');
        if (label) label.textContent = text;
    };

    try {
        const response = await fetch(`${API_BASE_URL}/health`, {
            method: 'GET',
            timeout: 3000
        });

        if (response.ok) {
            const data = await response.json();
            backendOnline = true;
            console.log('[后端] 连接成功:', data);
            setStatus('online', data.model_loaded ? '模型已就绪' : '服务已连接');
            // 更新顶部验证集准确率
            const accEl = document.getElementById('accuracyValue');
            if (accEl && typeof data.accuracy === 'number') {
                accEl.textContent = (data.accuracy * 100).toFixed(1) + '%';
            }
            showNotification('后端服务已连接', 'success');
        } else {
            backendOnline = false;
            console.warn('[后端] 服务异常，状态码:', response.status);
            setStatus('offline', '服务异常');
            showNotification('后端服务异常，将使用本地模拟模式', 'warning');
        }
    } catch (error) {
        backendOnline = false;
        console.warn('[后端] 无法连接，将使用本地模拟模式:', error.message);
        setStatus('offline', '后端未连接');
        showNotification('后端服务未启动，将使用本地模拟模式', 'info');
    }
}

// ===== 显示通知 =====
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 80px;
        right: 20px;
        padding: 12px 20px;
        border-radius: 8px;
        color: white;
        font-weight: 500;
        z-index: 10000;
        animation: slideIn 0.3s ease;
    `;
    
    const colors = {
        success: '#10b981',
        warning: '#f59e0b',
        error: '#ef4444',
        info: '#3b82f6'
    };
    notification.style.background = colors[type] || colors.info;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// ===== 事件监听器 =====
function initializeEventListeners() {
    // 文件输入变化
    fileInput.addEventListener('change', handleFileSelect);
    
    // 拖拽上传
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
    
    // 检测按钮
    detectBtn.addEventListener('click', handleDetection);
    
    // 导航链接
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            navLinks.forEach(l => l.classList.remove('active'));
            this.classList.add('active');
        });
    });
}

// ===== 滑块初始化 =====
function initializeSliders() {
    confidenceSlider.addEventListener('input', function() {
        confidenceValue.textContent = (this.value / 100).toFixed(2);
    });
    
    iouSlider.addEventListener('input', function() {
        iouValue.textContent = (this.value / 100).toFixed(2);
    });
}

// ===== 拖拽处理 =====
function handleDragOver(e) {
    e.preventDefault();
    uploadArea.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
}

function handleDrop(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    
    const files = Array.from(e.dataTransfer.files);
    handleFiles(files);
}

// ===== 文件选择处理 =====
function handleFileSelect(e) {
    const files = Array.from(e.target.files);
    handleFiles(files);
}

// ===== 文件处理 =====
function handleFiles(files) {
    const imageFiles = files.filter(file => file.type.match('image.*'));
    
    if (imageFiles.length === 0) {
        alert('请选择图片文件！');
        return;
    }
    
    imageFiles.forEach(file => {
        if (file.size > 10 * 1024 * 1024) { // 10MB
            alert(`文件 ${file.name} 超过10MB限制！`);
            return;
        }
        
        uploadedFiles.push(file);
        
        // 读取文件为 base64 并存储
        const reader = new FileReader();
        reader.onload = function(e) {
            uploadedFileDataUrls.push({
                name: file.name,
                dataUrl: e.target.result
            });
        };
        reader.readAsDataURL(file);
        
        displayPreview(file);
    });
    
    if (uploadedFiles.length > 0) {
        uploadPreview.style.display = 'block';
    }
}

// ===== 显示预览 =====
function displayPreview(file) {
    const reader = new FileReader();
    
    reader.onload = function(e) {
        const previewItem = document.createElement('div');
        previewItem.className = 'preview-item';
        previewItem.innerHTML = `
            <img src="${e.target.result}" alt="${file.name}">
            <button class="preview-remove" onclick="removePreview(this, '${file.name}')">×</button>
        `;
        previewGrid.appendChild(previewItem);
    };
    
    reader.readAsDataURL(file);
}

// ===== 移除预览 =====
function removePreview(button, fileName) {
    const previewItem = button.parentElement;
    previewGrid.removeChild(previewItem);
    
    uploadedFiles = uploadedFiles.filter(file => file.name !== fileName);
    uploadedFileDataUrls = uploadedFileDataUrls.filter(item => item.name !== fileName);
    
    if (uploadedFiles.length === 0) {
        uploadPreview.style.display = 'none';
    }
}

// ===== 检测处理 =====
async function handleDetection() {
    if (uploadedFiles.length === 0) {
        alert('请先上传图片！');
        return;
    }
    
    // 显示加载状态
    detectBtn.disabled = true;
    detectBtn.innerHTML = `
        <svg class="btn-icon-left" viewBox="0 0 24 24" fill="none" stroke="currentColor" style="animation: spin 1s linear infinite;">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/>
        </svg>
        检测中...
    `;
    
    // 显示加载动画
    const resultDisplay = document.getElementById('resultDisplay');
    resultDisplay.innerHTML = `
        <div class="result-loading">
            <div class="spinner"></div>
            <p>正在分析图片...</p>
        </div>
    `;
    
    try {
        if (backendOnline) {
            // 调用后端 API
            await performBackendDetection();
        } else {
            // 使用本地模拟模式
            await performLocalSimulation();
        }
    } catch (error) {
        console.error('[检测] 失败:', error);
        showNotification('检测失败: ' + error.message, 'error');
        resultDisplay.innerHTML = `
            <div class="result-loading">
                <div class="placeholder-icon" style="color: var(--error-color);">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/>
                    </svg>
                </div>
                <p class="placeholder-title" style="color: var(--text-primary);">检测失败</p>
                <p class="placeholder-sub">${error.message}</p>
            </div>
        `;
    } finally {
        // 重置按钮
        detectBtn.disabled = false;
        detectBtn.innerHTML = `
            <svg class="btn-icon-left" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
            </svg>
            开始检测
        `;
    }
}

// ===== 调用后端 API 检测 =====
async function performBackendDetection() {
    const confidence = parseFloat(confidenceSlider.value) / 100;
    const iou = parseFloat(iouSlider.value) / 100;
    
    // 获取选中的类别
    const selectedCategories = Array.from(
        document.querySelectorAll('.category-item input[type="checkbox"]:checked')
    ).map(cb => cb.dataset.category);
    
    const results = [];
    
    // 逐个上传图片进行检测
    for (const file of uploadedFiles) {
        const formData = new FormData();
        formData.append('image', file);
        formData.append('confidence', confidence.toString());
        formData.append('iou', iou.toString());
        selectedCategories.forEach(cat => formData.append('categories', cat));
        
        const response = await fetch(`${API_BASE_URL}/detect`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`检测请求失败: ${response.status}`);
        }
        
        const result = await response.json();
        
        // 如果后端保存了图片，使用保存的图片 URL
        if (result.saved_image) {
            result.savedImageUrl = `${API_BASE_URL}/detected_images/${result.saved_image}`;
        }
        
        results.push({
            fileName: file.name,
            ...result
        });
    }
    
    // 汇总结果
    const totalDetections = results.reduce((sum, r) => sum + r.total_detections, 0);
    const avgProcessingTime = results.reduce((sum, r) => sum + r.processing_time, 0) / results.length;
    const avgFps = results.reduce((sum, r) => sum + r.fps, 0) / results.length;
    
    // 显示结果
    displayResults(results, {
        totalDetections,
        avgProcessingTime,
        avgFps,
        modelUsed: results[0]?.model_used || 'unknown',
        modelName: results[0]?.model_name || ''
    });
    
    // 刷新已检测图片列表
    refreshDetectedImagesList();
}

// ===== 本地模拟检测 =====
async function performLocalSimulation() {
    // 模拟网络延迟
    await new Promise(resolve => setTimeout(resolve, 1500));
    
    const results = uploadedFiles.map((file, index) => {
        const numDetections = Math.floor(Math.random() * 5) + 1;
        const detections = [];
        
        for (let i = 0; i < numDetections; i++) {
            const classNames = ['Car', 'Pedestrian', 'Cyclist', 'Truck', 'Van'];
            const className = classNames[Math.floor(Math.random() * classNames.length)];
            const classIds = { 'Car': 0, 'Pedestrian': 1, 'Cyclist': 3, 'Truck': 4, 'Van': 2 };
            
            detections.push({
                class_id: classIds[className],
                class_name: className,
                confidence: parseFloat((Math.random() * 0.5 + 0.5).toFixed(3)),
                bbox: {
                    x_center: parseFloat((Math.random() * 0.8 + 0.1).toFixed(4)),
                    y_center: parseFloat((Math.random() * 0.8 + 0.1).toFixed(4)),
                    width: parseFloat((Math.random() * 0.2 + 0.05).toFixed(4)),
                    height: parseFloat((Math.random() * 0.2 + 0.05).toFixed(4))
                },
                color: getClassColor(classIds[className])
            });
        }
        
        return {
            fileName: file.name,
            detections,
            total_detections: numDetections,
            processing_time: parseFloat((Math.random() * 0.3 + 0.1).toFixed(3)),
            fps: parseFloat((Math.random() * 20 + 20).toFixed(1)),
            model_used: 'simulated'
        };
    });
    
    const totalDetections = results.reduce((sum, r) => sum + r.total_detections, 0);
    const avgProcessingTime = results.reduce((sum, r) => sum + r.processing_time, 0) / results.length;
    const avgFps = results.reduce((sum, r) => sum + r.fps, 0) / results.length;
    
    displayResults(results, {
        totalDetections,
        avgProcessingTime,
        avgFps,
        modelUsed: 'simulated'
    });
}

// ===== 获取类别颜色 =====
function getClassColor(classId) {
    const colors = {
        0: '#3b82f6',  // Car - 蓝色
        1: '#10b981',  // Pedestrian - 绿色
        2: '#8b5cf6',  // Van - 紫色
        3: '#f59e0b',  // Cyclist - 橙色
        4: '#ef4444',  // Truck - 红色
        5: '#6b7280',  // Misc - 灰色
        6: '#ec4899',  // Tram - 粉色
        7: '#14b8a6'   // Person_sitting - 青色
    };
    return colors[classId] || '#6b7280';
}

// ===== 在图片上绘制检测框 =====
function drawDetectionsOnImage(dataUrl, detections) {
    return new Promise((resolve) => {
        const img = new Image();
        img.onload = function() {
            const canvas = document.createElement('canvas');
            const ctx = canvas.getContext('2d');
            
            // 设置 canvas 尺寸与图片一致
            canvas.width = img.width;
            canvas.height = img.height;
            
            // 绘制原图
            ctx.drawImage(img, 0, 0);
            
            // 绘制检测框
            detections.forEach(det => {
                const { x_center, y_center, width, height } = det.bbox;
                const color = det.color || getClassColor(det.class_id);
                
                // 计算边界框坐标
                const x1 = (x_center - width / 2) * img.width;
                const y1 = (y_center - height / 2) * img.height;
                const x2 = (x_center + width / 2) * img.width;
                const y2 = (y_center + height / 2) * img.height;
                
                // 绘制边界框
                ctx.strokeStyle = color;
                ctx.lineWidth = 3;
                ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
                
                // 绘制标签背景
                const label = `${det.class_name} ${(det.confidence * 100).toFixed(1)}%`;
                ctx.font = 'bold 14px Inter, sans-serif';
                const textMetrics = ctx.measureText(label);
                const textWidth = textMetrics.width;
                const textHeight = 20;
                
                ctx.fillStyle = color;
                ctx.fillRect(x1, y1 - textHeight - 4, textWidth + 8, textHeight + 4);
                
                // 绘制标签文字
                ctx.fillStyle = 'white';
                ctx.fillText(label, x1 + 4, y1 - 6);
            });
            
            // 返回绘制后的图片 data URL
            resolve(canvas.toDataURL('image/jpeg', 0.9));
        };
        img.src = dataUrl;
    });
}

// ===== 显示检测结果 =====
async function displayResults(results, stats) {
    const resultDisplay = document.getElementById('resultDisplay');

    let html = `
        <div class="result-summary">
            <div>
                <div class="result-title">
                    检测完成
                    <span class="result-status-badge">已完成</span>
                </div>
                <div class="result-meta">
                    处理 ${results.length} 张图片 · 模型：${stats.modelUsed === 'simulated' ? '模拟模式' : (stats.modelName || 'YOLOv8')}
                </div>
            </div>
            <div class="result-metrics">
                <div class="result-metric">
                    <div class="metric-value">${stats.totalDetections}</div>
                    <div class="metric-label">检测目标</div>
                </div>
                <div class="result-metric">
                    <div class="metric-value metric-time">${stats.avgProcessingTime.toFixed(3)}s</div>
                    <div class="metric-label">平均耗时</div>
                </div>
                <div class="result-metric">
                    <div class="metric-value metric-fps">${stats.avgFps.toFixed(1)}</div>
                    <div class="metric-label">FPS</div>
                </div>
            </div>
        </div>
        <div class="result-list">
    `;

    // 显示每张图片的结果
    for (let i = 0; i < results.length; i++) {
        const result = results[i];
        const fileData = uploadedFileDataUrls.find(f => f.name === result.fileName);

        html += `
            <div class="result-item">
                <div class="result-item-header">
                    <span class="result-filename">${result.fileName}</span>
                    <span class="result-count">${result.total_detections} 个目标</span>
                </div>
        `;

        // 优先使用后端保存的带检测框图片
        let imageSrc = null;
        if (result.savedImageUrl) {
            imageSrc = result.savedImageUrl;
        } else if (fileData && result.detections && result.detections.length > 0) {
            imageSrc = await drawDetectionsOnImage(fileData.dataUrl, result.detections);
        } else if (fileData) {
            imageSrc = fileData.dataUrl;
        }

        if (imageSrc) {
            html += `
                <div class="result-image-wrap">
                    <img src="${imageSrc}" alt="${result.fileName} - 检测结果">
                </div>
            `;
        }

        // 检测目标列表
        if (result.detections && result.detections.length > 0) {
            html += `<div class="result-detections">`;
            result.detections.forEach(det => {
                html += `
                    <div class="det-chip">
                        <span class="det-dot" style="background: ${det.color};"></span>
                        <div class="det-info">
                            <div class="det-name">${det.class_name}</div>
                            <div class="det-conf">置信度 ${(det.confidence * 100).toFixed(1)}%</div>
                        </div>
                    </div>
                `;
            });
            html += `</div>`;
        } else {
            html += `<div class="result-empty">未检测到目标</div>`;
        }

        html += `</div>`;
    }

    html += `</div>`;

    resultDisplay.innerHTML = html;

    // 保存结果，供导出使用
    detectionResults = results;

    // 更新统计信息
    updateStats(stats);
}

// ===== 更新统计 =====
function updateStats(stats) {
    const statNumbers = document.querySelectorAll('.stat-number');
    statNumbers[0].textContent = stats.totalDetections;
    statNumbers[1].textContent = stats.avgProcessingTime.toFixed(2) + 's';
    statNumbers[2].textContent = Math.round(stats.avgFps);
}

// ===== 添加动画样式 =====
const style = document.createElement('style');
style.textContent = `
    @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// ===== 类别选择处理 =====
const categoryCheckboxes = document.querySelectorAll('.category-item input[type="checkbox"]');
categoryCheckboxes.forEach(checkbox => {
    const item = checkbox.closest('.category-item');
    const sync = () => {
        if (item) item.classList.toggle('checked', checkbox.checked);
    };
    checkbox.addEventListener('change', sync);
    sync();
});

// ===== 导出功能 =====
function exportResults() {
    if (detectionResults.length === 0) {
        alert('暂无检测结果可导出');
        return;
    }
    
    const dataStr = JSON.stringify(detectionResults, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `detection_results_${new Date().toISOString().slice(0, 10)}.json`;
    link.click();
    URL.revokeObjectURL(url);
}

// ===== 下载功能 =====
function downloadResults() {
    exportResults();
}

// ===== 刷新已检测图片列表（检测完成后调用，刷新记录库） =====
async function refreshDetectedImagesList() {
    try {
        const response = await fetch(`${API_BASE_URL}/detected_images`);
        if (!response.ok) return;

        const data = await response.json();
        console.log('[已检测图片]', data);

        // 同步刷新页面「检测记录库」画廊
        renderGallery(data.images || [], data.total || 0);
    } catch (error) {
        console.warn('[刷新已检测图片列表失败]', error);
    }
}

// ===== 检测记录库（SQLite 数据库画廊） =====
const GALLERY_CLASS_COLORS = {
    'Car': '#3b82f6', 'Pedestrian': '#10b981', 'Van': '#8b5cf6',
    'Cyclist': '#f59e0b', 'Truck': '#ef4444', 'Misc': '#6b7280',
    'Tram': '#ec4899', 'Person_sitting': '#14b8a6'
};

function initGallery() {
    const refreshBtn = document.getElementById('galleryRefreshBtn');
    const clearBtn = document.getElementById('galleryClearBtn');
    if (refreshBtn) refreshBtn.addEventListener('click', loadGallery);
    if (clearBtn) clearBtn.addEventListener('click', clearGallery);
    loadGallery();
}

async function loadGallery() {
    const grid = document.getElementById('galleryGrid');
    if (!grid) return;

    try {
        const response = await fetch(`${API_BASE_URL}/detected_images`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();

        renderGallery(data.images || [], data.total || 0);
    } catch (error) {
        console.warn('[加载检测记录库失败]', error);
        grid.innerHTML = `<div class="gallery-empty">无法连接后端数据库，请确认后端服务已启动</div>`;
    }
}

function renderGallery(images, total) {
    const grid = document.getElementById('galleryGrid');
    const countBadge = document.getElementById('galleryCount');
    if (!grid) return;

    if (countBadge) countBadge.textContent = `${total} 条记录`;

    if (!images || images.length === 0) {
        grid.innerHTML = `<div class="gallery-empty">暂无检测记录，完成一次检测后这里会自动显示</div>`;
        return;
    }

    grid.innerHTML = images.map(img => {
        const created = img.created ? img.created.replace('T', ' ').slice(0, 19) : '';
        const name = img.original_name || img.filename;
        const missing = img.file_exists === false
            ? '<div class="gallery-item-meta" style="color: var(--error-color);">图片文件已丢失</div>'
            : '';

        // 类别分布 chips
        let classChips = '';
        const counts = img.class_counts || {};
        Object.keys(counts).forEach(cls => {
            const color = GALLERY_CLASS_COLORS[cls] || '#6b7280';
            classChips += `<span class="gallery-class-chip" style="background: ${color}1a; color: ${color};">${cls} ×${counts[cls]}</span>`;
        });
        if (!classChips) classChips = '<span class="gallery-class-chip">无目标</span>';

        return `
            <div class="gallery-item" data-filename="${img.filename}">
                <img src="${API_BASE_URL}/detected_images/${encodeURIComponent(img.filename)}"
                     alt="${name}" loading="lazy"
                     onclick="openLightbox(this.src)">
                <div class="gallery-item-body">
                    <div class="gallery-item-name" title="${name}">${name}</div>
                    <div class="gallery-item-meta">
                        <span>${img.total_detections} 个目标</span>
                        <span>${created}</span>
                    </div>
                    ${missing}
                    <div class="gallery-item-classes">${classChips}</div>
                    <div class="gallery-item-actions">
                        <button class="gallery-btn" onclick="downloadGalleryImage('${img.filename}')">下载</button>
                        <button class="gallery-btn gallery-btn-danger" onclick="deleteGalleryImage('${img.filename}')">删除</button>
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

async function deleteGalleryImage(filename) {
    if (!confirm(`确定删除「${filename}」？图片文件与数据库记录都会删除。`)) return;

    try {
        const response = await fetch(`${API_BASE_URL}/detected_images/${encodeURIComponent(filename)}`, {
            method: 'DELETE'
        });
        const data = await response.json();

        if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);

        showNotification(data.message || '已删除', 'success');
        loadGallery();
    } catch (error) {
        showNotification('删除失败：' + error.message, 'error');
    }
}

async function clearGallery() {
    if (!confirm('确定清空全部检测记录？所有图片文件与数据库记录都会被删除。')) return;

    try {
        const response = await fetch(`${API_BASE_URL}/detected_images`, {
            method: 'DELETE'
        });
        const data = await response.json();

        if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);

        showNotification(data.message || '已清空', 'success');
        loadGallery();
    } catch (error) {
        showNotification('清空失败：' + error.message, 'error');
    }
}

function downloadGalleryImage(filename) {
    const link = document.createElement('a');
    link.href = `${API_BASE_URL}/detected_images/${encodeURIComponent(filename)}`;
    link.download = filename;
    link.click();
}

function openLightbox(src) {
    const box = document.createElement('div');
    box.className = 'gallery-lightbox';
    box.innerHTML = `<img src="${src}" alt="检测详情">`;
    box.addEventListener('click', () => box.remove());
    document.body.appendChild(box);
}

console.log('AI目标检测系统前端已加载');
console.log('后端 API 地址:', API_BASE_URL);