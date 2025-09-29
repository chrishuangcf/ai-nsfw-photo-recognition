// API Configuration
const API_BASE_URL = '/api';

// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const imageInput = document.getElementById('imageInput');
const previewSection = document.getElementById('previewSection');
const previewImage = document.getElementById('previewImage');
const removeImageBtn = document.getElementById('removeImage');
const analyzeBtn = document.getElementById('analyzeBtn');
const loadingSection = document.getElementById('loadingSection');
const resultsSection = document.getElementById('resultsSection');
const errorSection = document.getElementById('errorSection');
const newAnalysisBtn = document.getElementById('newAnalysisBtn');
const retryBtn = document.getElementById('retryBtn');

// State
let currentImageFile = null;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    checkOllamaStatus();
    setInterval(checkOllamaStatus, 10000); // Check status every 10 seconds
});

function initializeEventListeners() {
    // File input change
    imageInput.addEventListener('change', handleFileSelect);
    
    // Browse button - prevent event bubbling to upload area
    const browseBtn = document.getElementById('browseBtn');
    if (browseBtn) {
        browseBtn.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            imageInput.click();
        });
    }
    
    // Upload area click (but not when clicking the browse button)
    uploadArea.addEventListener('click', (e) => {
        // Don't trigger if clicking the browse button
        if (!e.target.closest('#browseBtn')) {
            imageInput.click();
        }
    });
    
    // Drag and drop events
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
    
    // Button events
    removeImageBtn.addEventListener('click', removeImage);
    analyzeBtn.addEventListener('click', analyzeImage);
    newAnalysisBtn.addEventListener('click', startNewAnalysis);
    retryBtn.addEventListener('click', analyzeImage);
}

function handleDragOver(e) {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
}

function handleDragLeave(e) {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
}

function handleDrop(e) {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileSelect({ target: { files: files } });
    }
}

function handleFileSelect(e) {
    const file = e.target.files[0];
    
    if (!file) return;
    
    // Validate file type
    if (!isValidImageFile(file)) {
        showError('Please select a valid image file (PNG, JPG, JPEG, GIF, BMP, WebP)');
        return;
    }
    
    // Validate file size (16MB limit)
    if (file.size > 16 * 1024 * 1024) {
        showError('File size too large. Please select an image smaller than 16MB.');
        return;
    }
    
    currentImageFile = file;
    displayImagePreview(file);
}

function isValidImageFile(file) {
    const validTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/gif', 'image/bmp', 'image/webp'];
    return validTypes.includes(file.type);
}

function displayImagePreview(file) {
    const reader = new FileReader();
    
    reader.onload = function(e) {
        previewImage.src = e.target.result;
        showSection(previewSection);
        hideAllOtherSections(previewSection);
    };
    
    reader.readAsDataURL(file);
}

function removeImage() {
    currentImageFile = null;
    previewImage.src = '';
    imageInput.value = '';
    showSection(document.querySelector('.upload-section'));
    hideAllOtherSections(document.querySelector('.upload-section'));
}

function analyzeImage() {
    if (!currentImageFile) {
        showError('Please select an image first');
        return;
    }
    
    showSection(loadingSection);
    hideAllOtherSections(loadingSection);
    
    // Update loading message for longer wait times
    updateLoadingMessage();
    
    const formData = new FormData();
    formData.append('image', currentImageFile);
    
    fetch(`${API_BASE_URL}/analyze`, {
        method: 'POST',
        body: formData
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return response.json();
    })
    .then(data => {
        if (data.success) {
            displayResults(data.analysis);
        } else {
            throw new Error(data.error || 'Analysis failed');
        }
    })
    .catch(error => {
        console.error('Analysis error:', error);
        let errorMessage;
        
        if (error.message.includes('timeout')) {
            errorMessage = 'Analysis timed out. The AI model may be overloaded. Please try again in a few minutes.';
        } else if (error.message.includes('404')) {
            errorMessage = 'Analysis service not available. Please check if the AI model is loaded.';
        } else {
            errorMessage = `Analysis failed: ${error.message}`;
        }
        
        showError(errorMessage);
    });
}

function updateLoadingMessage() {
    const loader = document.querySelector('.loader p');
    const smallText = document.querySelector('.loader small');
    
    if (loader && smallText) {
        let seconds = 0;
        const interval = setInterval(() => {
            seconds += 5;
            if (seconds <= 30) {
                smallText.textContent = `This may take a few moments (${seconds}s)`;
            } else if (seconds <= 60) {
                smallText.textContent = `Processing large image, please wait (${seconds}s)`;
            } else if (seconds <= 120) {
                smallText.textContent = `AI analysis in progress, almost done (${seconds}s)`;
            } else {
                smallText.textContent = `Analysis taking longer than expected (${seconds}s)`;
            }
        }, 5000);
        
        // Clear interval when loading section is hidden
        const observer = new MutationObserver((mutations) => {
            mutations.forEach((mutation) => {
                if (mutation.target.style.display === 'none') {
                    clearInterval(interval);
                    observer.disconnect();
                }
            });
        });
        observer.observe(loadingSection, { attributes: true, attributeFilter: ['style'] });
    }
}

function displayResults(analysis) {
    // Display the analyzed image preview
    displayImageResult();
    
    // Display safety assessment
    displaySafetyAssessment(analysis.safety_assessment);
    
    // Display content analysis
    displayContentAnalysis(analysis.content_analysis);
    
    // Display detected objects
    displayDetectedObjects(analysis.objects_detected);
    
    // Display description
    displayDescription(analysis.description);
    
    showSection(resultsSection);
    hideAllOtherSections(resultsSection);
}

function displayImageResult() {
    if (!currentImageFile) return;
    
    const resultPreviewImage = document.getElementById('resultPreviewImage');
    const imageInfo = document.getElementById('imageInfo');
    
    // Set the image source to the same as the preview
    resultPreviewImage.src = previewImage.src;
    
    // Add image information
    imageInfo.innerHTML = `
        <p class="filename">${currentImageFile.name}</p>
        <p class="filesize">${formatFileSize(currentImageFile.size)}</p>
        <p>Type: ${currentImageFile.type}</p>
    `;
}

function displaySafetyAssessment(safety) {
    const safetyStatus = document.getElementById('safetyStatus');
    const riskLevel = document.getElementById('riskLevel');
    const safetyReasons = document.getElementById('safetyReasons');
    
    // Safety status
    safetyStatus.className = `safety-status ${safety.is_safe ? 'safe' : 'unsafe'}`;
    safetyStatus.innerHTML = `
        <i class="fas ${safety.is_safe ? 'fa-check-circle' : 'fa-exclamation-triangle'}"></i>
        <span>${safety.is_safe ? 'Content appears safe' : 'Potentially unsafe content detected'}</span>
    `;
    
    // Risk level
    riskLevel.className = `risk-level ${safety.risk_level}`;
    riskLevel.textContent = `Risk Level: ${safety.risk_level.toUpperCase()}`;
    
    // Safety reasons
    if (safety.reasons && safety.reasons.length > 0) {
        safetyReasons.innerHTML = `
            <h4>Analysis Details:</h4>
            <ul>
                ${safety.reasons.map(reason => `<li>${reason}</li>`).join('')}
            </ul>
        `;
    } else {
        safetyReasons.innerHTML = '<p>No specific concerns identified.</p>';
    }
}

function displayContentAnalysis(content) {
    const contentFlags = document.getElementById('contentFlags');
    
    const flags = [
        { key: 'contains_firearms', label: 'Firearms', icon: 'fa-crosshairs' },
        { key: 'contains_weapons', label: 'Weapons', icon: 'fa-sword' },
        { key: 'contains_sexual_content', label: 'Sexual Content', icon: 'fa-ban' },
        { key: 'contains_nudity', label: 'Nudity', icon: 'fa-user-times' },
        { key: 'contains_violence', label: 'Violence', icon: 'fa-fist-raised' },
        { key: 'contains_drugs', label: 'Drugs', icon: 'fa-pills' }
    ];
    
    contentFlags.innerHTML = flags.map(flag => {
        const detected = content[flag.key];
        return `
            <div class="content-flag ${detected ? 'detected' : 'clear'}">
                <i class="fas ${flag.icon}"></i>
                <span>${flag.label}: ${detected ? 'Detected' : 'Clear'}</span>
            </div>
        `;
    }).join('');
}

function displayDetectedObjects(objects) {
    const objectsList = document.getElementById('objectsList');
    
    if (objects && objects.length > 0) {
        objectsList.innerHTML = objects.map(object => 
            `<span class="object-tag">${object}</span>`
        ).join('');
    } else {
        objectsList.innerHTML = '<p>No specific objects detected in the analysis.</p>';
    }
}

function displayDescription(description) {
    const descriptionElement = document.getElementById('imageDescription');
    descriptionElement.textContent = description || 'No description available.';
}

function startNewAnalysis() {
    removeImage();
}

function showError(message) {
    const errorMessage = document.getElementById('errorMessage');
    errorMessage.textContent = message;
    
    showSection(errorSection);
    hideAllOtherSections(errorSection);
}

function showSection(section) {
    section.style.display = 'block';
}

function hideAllOtherSections(activeSection) {
    const sections = [
        document.querySelector('.upload-section'),
        previewSection,
        loadingSection,
        resultsSection,
        errorSection
    ];
    
    sections.forEach(section => {
        if (section !== activeSection) {
            section.style.display = 'none';
        }
    });
}

function checkOllamaStatus() {
    const statusIndicator = document.getElementById('statusIndicator');
    const statusLight = statusIndicator.querySelector('.status-light');
    const statusText = statusIndicator.querySelector('.status-text');
    const uploadContent = document.querySelector('.upload-content');

    fetch(`${API_BASE_URL}/status`)
        .then(response => {
            return response.json().then(data => ({ status: response.status, data }));
        })
        .then(({ status, data }) => {
            if (status === 200 && data.status === 'ready') {
                // Ollama is ready and models are loaded
                statusLight.className = 'status-light online';
                statusText.textContent = 'Ready';
                uploadArea.classList.remove('disabled');
                uploadContent.querySelector('h3').textContent = 'Drop your image here or click to browse';
            } else if (status === 202 && data.status === 'loading') {
                // Ollama is running but models are still loading
                statusLight.className = 'status-light loading';
                statusText.textContent = 'Loading Models...';
                uploadArea.classList.add('disabled');
                uploadContent.querySelector('h3').textContent = data.message || 'Models are loading. Please wait.';
            } else {
                // Ollama is offline or error
                throw new Error(data.message || 'Service unavailable');
            }
        })
        .catch((error) => {
            statusLight.className = 'status-light offline';
            statusText.textContent = 'Offline';
            uploadArea.classList.add('disabled');
            uploadContent.querySelector('h3').textContent = 'Service is offline. Please wait.';
        });
}

// Utility functions
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Error handling for uncaught errors
window.addEventListener('error', function(e) {
    console.error('Uncaught error:', e.error);
    showError('An unexpected error occurred. Please try again.');
});

// Handle fetch errors globally
window.addEventListener('unhandledrejection', function(e) {
    console.error('Unhandled promise rejection:', e.reason);
    showError('A network error occurred. Please check your connection and try again.');
});
