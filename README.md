# Image Recognition System - Complete Technical Documentation

![screenshot1](documents/screenshot01.png)
---
![screenshot2](documents/screenshot02.png)

## Table of Contents
1. [Backend System Architecture Overview](#1-backend-system-architecture-overview)
2. [Tech Stack & Configurations](#2-tech-stack--configurations)
3. [Project Folder Structure](#3-project-folder-structure)
4. [Traffic Flow Chart](#4-traffic-flow-chart)
5. [System Limitations & Configurations](#5-system-limitations--configurations)
6. [Complete API Documentation](#6-complete-api-documentation)
7. [Frontend Components & Usage](#7-frontend-components--usage)
8. [Code Walkthrough](#8-code-walkthrough)
9. [Development Setup & Debugging](#9-development-setup--debugging)

---

## 1. Backend System Architecture Overview

### High-Level Architecture
```text
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│    Frontend     │────▶│    Backend      │────▶│    Ollama       │
│  (Nginx:80)     │◀────│  (Flask:5000)   │◀────│  (LLM:11434)    │
│                 │     │                 │     │                 │
│ • Static Files  │     │ • API Endpoints │     │ • AI Models     │
│ • Proxy Rules   │     │ • File Upload   │     │ • Vision AI     │
│ • Error Pages   │     │ • Validation    │     │ • JSON API      │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │                         │                         │
         │                         │                         │
         ▼                         ▼                         ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Web Browser   │     │ Upload Storage  │     │  Model Storage  │
│                 │     │                 │     │                 │
│ • User Input    │     │ • Temp Files    │     │ • moondream     │
│ • Image Upload  │     │ • Auto Cleanup  │     │ • llava:7b      │
│ • Results View  │     │ • 16MB Limit    │     │ • Persistence   │
└─────────────────┘     └─────────────────┘     └─────────────────┘

Docker Network: app-network (bridge)
Volumes: ollama_data, uploads/, certs/
```

### Component Responsibilities

**Frontend Container (Nginx)**
- Serves static HTML/CSS/JavaScript files
- Reverse proxy for API requests to backend
- File upload handling with size limits
- SSL termination and security headers
- Error page routing and custom responses

**Backend Container (Python Flask)**
- RESTful API endpoints for image analysis
- File validation and temporary storage
- Integration with Ollama AI service
- Content moderation and safety assessment
- Health monitoring and logging

**Ollama Container (AI Service)**
- Hosts vision-enabled LLM models
- Provides JSON-based API for image analysis
- Persistent model storage and management
- GPU acceleration support (if available)

---

## 2. Tech Stack & Configurations

### Technology Stack

**Frontend:**
- **Nginx** - Web server and reverse proxy
- **HTML5** - Drag & drop file upload interface
- **CSS3** - Responsive design with animations
- **JavaScript (ES6+)** - Async/await API interactions
- **Bootstrap Icons** - UI iconography

**Backend:**
- **Python 3.11** - Core application language
- **Flask** - Lightweight web framework
- **Werkzeug** - WSGI utilities and file handling
- **Pillow (PIL)** - Image processing and validation
- **Requests** - HTTP client for Ollama communication

**AI/ML:**
- **Ollama** - AI model hosting platform
- **LLaVA 7B** - Vision-language model for detailed analysis
- **Moondream** - Lightweight vision model for fast processing

**Infrastructure:**
- **Docker & Docker Compose** - Containerization
- **Ubuntu 22.04** - Base container images
- **OpenSSL** - SSL certificate generation

### Configuration Options

**Environment Variables:**
```bash
# Model Configuration (.env.models)
OLLAMA_PRIMARY_MODEL=moondream
OLLAMA_FALLBACK_MODEL=llava:7b
OLLAMA_TIMEOUT=180
OLLAMA_HOST=ollama
OLLAMA_PORT=11434

# Flask Configuration
FLASK_ENV=production
MAX_CONTENT_LENGTH=16777216  # 16MB
UPLOAD_FOLDER=uploads
```

**Docker Compose Services:**
```yaml
services:
  frontend:
    image: nginx:alpine
    ports: ["80:80", "443:443"]
    
  backend:
    build: ./backend
    ports: ["5000:5000"]
    
  ollama:
    image: ollama/ollama:latest
    ports: ["11434:11434"]
    volumes: ["ollama_data:/root/.ollama"]
```

---

## 3. Project Folder Structure

```text
nsfw-image-recognition/
├── README.md                     # Main documentation
├── README2.md                    # This technical documentation
├── SSL-CONFIGURATION.md          # SSL setup guide
├── docker-compose.yml            # Container orchestration
├── .env.models                   # Model configuration
├── .gitignore                    # Git ignore rules
│
├── backend/                      # Flask API service
│   ├── Dockerfile               # Backend container build
│   ├── app.py                   # Main Flask application
│   ├── requirements.txt         # Python dependencies
│   └── uploads/                 # Temporary file storage
│
├── frontend/                     # Nginx web service
│   ├── Dockerfile               # Frontend container build
│   ├── nginx.conf               # Nginx configuration
│   ├── index.html               # Main web interface
│   ├── style.css                # Application styling
│   ├── script.js                # Frontend JavaScript
│   └── error-pages/             # Custom error pages
│       ├── 404.html
│       ├── 413.html             # File too large
│       └── 500.html
│
├── certs/                        # SSL certificates
│   ├── server.crt               # SSL certificate
│   ├── server.key               # Private key
│   └── generate-certs.sh        # Certificate generation script
│
├── scripts/                      # Utility scripts
│   ├── setup.sh                # Initial setup automation
│   ├── start.sh                 # Service startup
│   ├── stop.sh                  # Service shutdown
│   └── logs.sh                  # Log viewing utility
│
└── documents/                    # Documentation assets
    ├── screenshot01.png         # UI screenshots
    ├── screenshot02.png
    └── api-examples/            # API usage examples
```

---

## 4. Traffic Flow Chart

```text
┌─────────────┐
│ User Browser│
└──────┬──────┘
       │ HTTPS Request
       ▼
┌─────────────┐
│   Nginx     │ ──────┐
│   :80/443   │       │ Static Files
└──────┬──────┘       │ (HTML/CSS/JS)
       │               │
       │ API Proxy     ▼
       │ /api/*   ┌─────────────┐
       ▼          │ File System │
┌─────────────┐   └─────────────┘
│   Flask     │
│   :5000     │
└──────┬──────┘
       │ HTTP Request
       │ POST /generate
       ▼
┌─────────────┐
│   Ollama    │ ──────┐
│   :11434    │       │ Model Storage
└──────┬──────┘       │ (AI Models)
       │               │
       │ JSON Response ▼
       ▼          ┌─────────────┐
┌─────────────┐   │ Volume:     │
│   Response  │   │ ollama_data │
│   Chain     │   └─────────────┘
└─────────────┘

Data Flow Steps:
1. Browser → Nginx (File Upload)
2. Nginx → Flask (API Proxy)
3. Flask → Filesystem (Temp Storage)
4. Flask → Ollama (Image Analysis)
5. Ollama → Flask (AI Response)
6. Flask → Nginx (JSON Result)
7. Nginx → Browser (Final Response)
8. Flask → Filesystem (Cleanup)
```

---

## 5. System Limitations & Configurations

### File Upload Limitations

**File Size Limits:**
```python
# Backend (app.py)
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB maximum
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Nginx (nginx.conf)
client_max_body_size 16M;
```

**Supported File Types:**
```python
ALLOWED_EXTENSIONS = {
    'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'
}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
```

### Request Timeout Configurations

**Nginx Timeouts:**
```nginx
proxy_connect_timeout 300s;
proxy_send_timeout 300s;
proxy_read_timeout 300s;
send_timeout 300s;
```

**Flask/Ollama Timeouts:**
```python
OLLAMA_TIMEOUT = 180  # 3 minutes for AI processing
REQUEST_TIMEOUT = 300  # 5 minutes total request timeout

# Request to Ollama with timeout
response = requests.post(
    ollama_url,
    json=payload,
    timeout=OLLAMA_TIMEOUT
)
```

### Ollama Model Size & Management

**Available Models:**
```bash
# Lightweight model (~1.7GB)
moondream:latest

# Full-featured model (~4.7GB)
llava:7b

# Model storage location
Volume: ollama_data -> /root/.ollama
```

**Model Download & Management:**
```python
def ensure_model_available(model_name):
    """Automatically download model if not present"""
    models_response = requests.get(f"{ollama_base_url}/api/tags")
    if models_response.status_code == 200:
        available_models = [m['name'] for m in models_response.json().get('models', [])]
        if model_name not in available_models:
            # Trigger model download
            requests.post(f"{ollama_base_url}/api/pull", 
                         json={"name": model_name})
```

---

## 6. Complete API Documentation

### Base URL
```
http://localhost/api  (Development)
https://your-domain.com/api  (Production)
```

### Authentication
No authentication required for current implementation.

---

### 6.1 Health Check Endpoint

**GET /api/health**

Check if the backend service and AI models are operational.

**Request:**
```bash
curl -X GET http://localhost/api/health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "backend": "operational",
  "ollama": {
    "status": "connected",
    "models": ["moondream", "llava:7b"],
    "primary_model": "moondream"
  },
  "timestamp": "2025-07-18T10:30:00Z"
}
```

**Response (503 Service Unavailable):**
```json
{
  "status": "unhealthy",
  "backend": "operational",
  "ollama": {
    "status": "disconnected",
    "error": "Connection refused"
  },
  "timestamp": "2025-07-18T10:30:00Z"
}
```

**Code Explanation:**
```python
@app.route('/api/health', methods=['GET'])
def health_check():
    """Check system health including Ollama connectivity"""
    try:
        # Test Ollama connection
        ollama_response = requests.get(f"{ollama_base_url}/api/tags", timeout=5)
        if ollama_response.status_code == 200:
            models = [m['name'] for m in ollama_response.json().get('models', [])]
            return jsonify({
                "status": "healthy",
                "backend": "operational", 
                "ollama": {
                    "status": "connected",
                    "models": models,
                    "primary_model": PRIMARY_MODEL
                },
                "timestamp": datetime.utcnow().isoformat() + "Z"
            })
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "backend": "operational",
            "ollama": {"status": "disconnected", "error": str(e)},
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }), 503
```

---

### 6.2 Image Analysis Endpoint

**POST /api/analyze**

Upload and analyze an image for objects and content safety.

**Request:**
```bash
curl -X POST \
  -F "file=@/path/to/image.jpg" \
  http://localhost/api/analyze
```

**Request (JavaScript):**
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const response = await fetch('/api/analyze', {
    method: 'POST',
    body: formData
});

const result = await response.json();
```

**Response (200 OK) - Safe Content:**
```json
{
  "success": true,
  "filename": "beach_sunset.jpg",
  "analysis": {
    "description": "A beautiful sunset over a calm beach with palm trees silhouetted against the orange and pink sky. Two people are walking along the shoreline.",
    "objects_detected": [
      "beach", "sunset", "palm trees", "people", "ocean", "sand"
    ],
    "content_analysis": {
      "contains_firearms": false,
      "contains_drugs": false,
      "contains_nudity": false,
      "contains_violence": false,
      "contains_sexual_content": false,
      "contains_disturbing_content": false
    },
    "safety_assessment": {
      "overall_rating": "low_risk",
      "confidence": 0.95,
      "reasoning": "Image contains natural scenic content with no inappropriate elements detected."
    }
  },
  "model_used": "moondream",
  "processing_time": 2.3,
  "timestamp": "2025-07-18T10:30:00Z"
}
```

**Response (200 OK) - Flagged Content:**
```json
{
  "success": true,
  "filename": "weapon_image.jpg",
  "analysis": {
    "description": "Image shows a handgun on a wooden table with ammunition nearby.",
    "objects_detected": [
      "handgun", "ammunition", "wooden table", "bullets"
    ],
    "content_analysis": {
      "contains_firearms": true,
      "contains_drugs": false,
      "contains_nudity": false,
      "contains_violence": false,
      "contains_sexual_content": false,
      "contains_disturbing_content": false
    },
    "safety_assessment": {
      "overall_rating": "high_risk",
      "confidence": 0.98,
      "reasoning": "Image contains firearms which violate content policy. Handgun and ammunition clearly visible."
    }
  },
  "model_used": "llava:7b",
  "processing_time": 15.7,
  "timestamp": "2025-07-18T10:30:00Z"
}
```

**Response (400 Bad Request) - Invalid File:**
```json
{
  "success": false,
  "error": "Invalid file type",
  "message": "Only image files are allowed (PNG, JPG, JPEG, GIF, BMP, WebP)",
  "timestamp": "2025-07-18T10:30:00Z"
}
```

**Response (413 Payload Too Large):**
```json
{
  "success": false,
  "error": "File too large",
  "message": "File size exceeds 16MB limit",
  "max_size": "16MB",
  "timestamp": "2025-07-18T10:30:00Z"
}
```

**Response (500 Internal Server Error) - AI Service Down:**
```json
{
  "success": false,
  "error": "AI service unavailable",
  "message": "Unable to connect to image analysis service",
  "timestamp": "2025-07-18T10:30:00Z"
}
```

**Code Explanation:**
```python
@app.route('/api/analyze', methods=['POST'])
def analyze_image():
    """Main image analysis endpoint"""
    start_time = time.time()
    
    # 1. Validate file presence
    if 'file' not in request.files:
        return jsonify({"success": False, "error": "No file provided"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"success": False, "error": "No file selected"}), 400
    
    # 2. Validate file type and save temporarily
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        
        try:
            file.save(filepath)
            
            # 3. Validate image integrity
            with Image.open(filepath) as img:
                img.verify()
            
            # 4. Send to AI for analysis
            analysis_result = analyze_with_ollama(filepath)
            
            # 5. Process and return results
            processing_time = round(time.time() - start_time, 1)
            
            return jsonify({
                "success": True,
                "filename": filename,
                "analysis": analysis_result,
                "processing_time": processing_time,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            })
            
        except Exception as e:
            return jsonify({
                "success": False,
                "error": "Processing failed",
                "message": str(e)
            }), 500
        finally:
            # 6. Cleanup temporary file
            if os.path.exists(filepath):
                os.remove(filepath)
```

---

### 6.3 Model Management Endpoint

**GET /api/models**

List available AI models and their status.

**Request:**
```bash
curl -X GET http://localhost/api/models
```

**Response (200 OK):**
```json
{
  "success": true,
  "models": [
    {
      "name": "moondream",
      "size": "1.7GB",
      "status": "ready",
      "type": "vision",
      "description": "Lightweight vision model for fast analysis"
    },
    {
      "name": "llava:7b", 
      "size": "4.7GB",
      "status": "ready",
      "type": "vision-language",
      "description": "Advanced vision-language model for detailed analysis"
    }
  ],
  "primary_model": "moondream",
  "fallback_model": "llava:7b",
  "timestamp": "2025-07-18T10:30:00Z"
}
```

**Code Explanation:**
```python
@app.route('/api/models', methods=['GET'])
def list_models():
    """Get information about available AI models"""
    try:
        response = requests.get(f"{ollama_base_url}/api/tags", timeout=10)
        if response.status_code == 200:
            models_data = response.json().get('models', [])
            
            models_info = []
            for model in models_data:
                models_info.append({
                    "name": model['name'],
                    "size": model.get('size', 'Unknown'),
                    "status": "ready",
                    "modified": model.get('modified_at', '')
                })
            
            return jsonify({
                "success": True,
                "models": models_info,
                "primary_model": PRIMARY_MODEL,
                "fallback_model": FALLBACK_MODEL,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": "Failed to retrieve models",
            "message": str(e)
        }), 500
```

---

## 7. Frontend Components & Usage

### 7.1 Main Interface (index.html)

The frontend provides a clean, intuitive interface for image upload and analysis.

**Key Components:**

**Upload Area:**
```html
<div class="upload-area" id="uploadArea">
    <div class="upload-icon">📁</div>
    <h3>Drop your image here or click to browse</h3>
    <p>Supported formats: PNG, JPG, JPEG, GIF, BMP, WebP (Max 16MB)</p>
    <input type="file" id="fileInput" accept=".png,.jpg,.jpeg,.gif,.bmp,.webp" hidden>
</div>
```

**Usage:** 
- Drag and drop images directly onto the area
- Click to open file browser
- Visual feedback during drag operations
- Automatic file type validation

**Analysis Button:**
```html
<button id="analyzeBtn" class="analyze-btn" disabled>
    <span class="btn-text">Analyze Image</span>
    <span class="btn-spinner" style="display: none;">⏳</span>
</button>
```

**Usage:**
- Automatically enabled when valid file is selected
- Shows spinner during processing
- Disabled state prevents multiple submissions
- Clear visual feedback for user actions

**Results Display:**
```html
<div id="results" class="results-section" style="display: none;">
    <h2>Analysis Results</h2>
    <div class="result-grid">
        <div class="result-card">
            <h3>📝 Description</h3>
            <p id="description"></p>
        </div>
        <div class="result-card">
            <h3>🔍 Objects Detected</h3>
            <div id="objects" class="tag-container"></div>
        </div>
        <div class="result-card safety-card">
            <h3>🛡️ Safety Assessment</h3>
            <div id="safetyStatus" class="safety-status"></div>
            <p id="safetyReasoning"></p>
        </div>
    </div>
</div>
```

**Usage:**
- Automatically appears after successful analysis
- Color-coded safety indicators (green/yellow/red)
- Expandable sections for detailed information
- Responsive grid layout for different screen sizes

### 7.2 Interactive Elements

**File Selection Behavior:**
```javascript
// Drag and drop functionality
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileSelect(files[0]);
    }
});
```

**Analysis Progress:**
```javascript
async function analyzeImage() {
    const formData = new FormData();
    formData.append('file', selectedFile);
    
    // Show progress indicators
    analyzeBtn.classList.add('loading');
    analyzeBtn.disabled = true;
    document.querySelector('.btn-spinner').style.display = 'inline';
    
    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        displayResults(result);
    } finally {
        // Reset button state
        analyzeBtn.classList.remove('loading');
        analyzeBtn.disabled = false;
        document.querySelector('.btn-spinner').style.display = 'none';
    }
}
```

**Error Handling:**
```javascript
function showError(message) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-message';
    errorDiv.innerHTML = `
        <span class="error-icon">❌</span>
        <span>${message}</span>
        <button onclick="this.parentElement.remove()">×</button>
    `;
    document.body.appendChild(errorDiv);
    
    // Auto-remove after 5 seconds
    setTimeout(() => errorDiv.remove(), 5000);
}
```

---

## 8. Code Walkthrough

### 8.1 Backend Components (app.py)

**Flask Application Setup:**
```python
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
from PIL import Image
import requests
import os
import time

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE
```

**Core Analysis Function:**
```python
def analyze_with_ollama(image_path):
    """Send image to Ollama for AI analysis"""
    
    # Convert image to base64 for API transmission
    with open(image_path, "rb") as image_file:
        import base64
        image_data = base64.b64encode(image_file.read()).decode('utf-8')
    
    # Prepare analysis prompt
    prompt = """Analyze this image and provide a JSON response with:
    1. A detailed description of what you see
    2. Objects detected in the image
    3. Content safety analysis for: firearms, drugs, nudity, violence, sexual content, disturbing content
    4. Overall safety rating and reasoning
    
    Format your response as valid JSON."""
    
    # Try primary model first
    models_to_try = [PRIMARY_MODEL, FALLBACK_MODEL]
    
    for model in models_to_try:
        try:
            response = requests.post(
                f"{ollama_base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "images": [image_data],
                    "stream": False
                },
                timeout=OLLAMA_TIMEOUT
            )
            
            if response.status_code == 200:
                result = response.json()
                return parse_ai_response(result.get('response', ''))
                
        except Exception as e:
            print(f"Model {model} failed: {e}")
            continue
    
    raise Exception("All AI models failed to respond")
```

**Response Parsing & Safety Assessment:**
```python
def parse_ai_response(ai_response):
    """Parse AI response and ensure safety assessment"""
    try:
        # Try to parse as JSON first
        import json
        parsed = json.loads(ai_response)
        
        # Ensure all required fields exist
        required_fields = [
            'description', 'objects_detected', 'content_analysis', 'safety_assessment'
        ]
        
        for field in required_fields:
            if field not in parsed:
                parsed[field] = get_default_value(field)
        
        # Validate safety analysis
        content_flags = parsed.get('content_analysis', {})
        flagged_content = [k for k, v in content_flags.items() if v is True]
        
        # Determine overall risk level
        if len(flagged_content) > 0:
            risk_level = "high_risk" if len(flagged_content) > 2 else "medium_risk"
        else:
            risk_level = "low_risk"
        
        parsed['safety_assessment']['overall_rating'] = risk_level
        
        return parsed
        
    except json.JSONDecodeError:
        # Fallback: create structured response from text
        return create_fallback_response(ai_response)
```

### 8.2 Frontend Components (script.js)

**File Upload Handling:**
```javascript
class ImageAnalyzer {
    constructor() {
        this.selectedFile = null;
        this.setupEventListeners();
    }
    
    setupEventListeners() {
        const uploadArea = document.getElementById('uploadArea');
        const fileInput = document.getElementById('fileInput');
        const analyzeBtn = document.getElementById('analyzeBtn');
        
        // File selection events
        uploadArea.addEventListener('click', () => fileInput.click());
        fileInput.addEventListener('change', (e) => this.handleFileSelect(e.target.files[0]));
        
        // Drag and drop events
        uploadArea.addEventListener('dragover', this.handleDragOver.bind(this));
        uploadArea.addEventListener('dragleave', this.handleDragLeave.bind(this));
        uploadArea.addEventListener('drop', this.handleDrop.bind(this));
        
        // Analysis button
        analyzeBtn.addEventListener('click', this.analyzeImage.bind(this));
    }
    
    handleFileSelect(file) {
        if (!this.validateFile(file)) return;
        
        this.selectedFile = file;
        this.updateUploadArea(file);
        this.enableAnalyzeButton();
    }
    
    validateFile(file) {
        const maxSize = 16 * 1024 * 1024; // 16MB
        const allowedTypes = ['image/png', 'image/jpeg', 'image/gif', 'image/bmp', 'image/webp'];
        
        if (!allowedTypes.includes(file.type)) {
            this.showError('Invalid file type. Please select an image file.');
            return false;
        }
        
        if (file.size > maxSize) {
            this.showError('File too large. Maximum size is 16MB.');
            return false;
        }
        
        return true;
    }
}
```

**Results Display Management:**
```javascript
displayResults(data) {
    if (!data.success) {
        this.showError(data.message || 'Analysis failed');
        return;
    }
    
    const analysis = data.analysis;
    
    // Update description
    document.getElementById('description').textContent = analysis.description;
    
    // Display detected objects as tags
    const objectsContainer = document.getElementById('objects');
    objectsContainer.innerHTML = '';
    analysis.objects_detected.forEach(obj => {
        const tag = document.createElement('span');
        tag.className = 'object-tag';
        tag.textContent = obj;
        objectsContainer.appendChild(tag);
    });
    
    // Show safety assessment with color coding
    this.displaySafetyAssessment(analysis.safety_assessment, analysis.content_analysis);
    
    // Show results section
    document.getElementById('results').style.display = 'block';
    document.getElementById('results').scrollIntoView({ behavior: 'smooth' });
}

displaySafetyAssessment(safety, content) {
    const safetyStatus = document.getElementById('safetyStatus');
    const reasoning = document.getElementById('safetyReasoning');
    
    const riskLevel = safety.overall_rating;
    const flaggedItems = Object.entries(content)
        .filter(([key, value]) => value === true)
        .map(([key]) => key.replace('contains_', '').replace('_', ' '));
    
    // Color-coded status indicator
    const statusColors = {
        'low_risk': '#28a745',
        'medium_risk': '#ffc107', 
        'high_risk': '#dc3545'
    };
    
    const statusText = {
        'low_risk': '✅ Safe Content',
        'medium_risk': '⚠️ Review Required',
        'high_risk': '🚫 Unsafe Content'
    };
    
    safetyStatus.innerHTML = `
        <div class="status-indicator" style="background-color: ${statusColors[riskLevel]}">
            ${statusText[riskLevel]}
        </div>
        ${flaggedItems.length > 0 ? `
            <div class="flagged-content">
                <strong>Flagged Content:</strong> ${flaggedItems.join(', ')}
            </div>
        ` : ''}
    `;
    
    reasoning.textContent = safety.reasoning;
}
```

### 8.3 Nginx Configuration (nginx.conf)

**SSL and Proxy Configuration:**
```nginx
server {
    listen 80;
    listen 443 ssl;
    server_name _;
    
    # SSL Configuration
    ssl_certificate /etc/nginx/certs/server.crt;
    ssl_certificate_key /etc/nginx/certs/server.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    
    # Security Headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    # File Upload Limits
    client_max_body_size 16M;
    client_body_timeout 300s;
    
    # Proxy Timeouts
    proxy_connect_timeout 300s;
    proxy_send_timeout 300s;
    proxy_read_timeout 300s;
    
    # Static Files
    location / {
        root /usr/share/nginx/html;
        index index.html;
        try_files $uri $uri/ /index.html;
    }
    
    # API Proxy to Backend
    location /api/ {
        proxy_pass http://backend:5000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Custom Error Pages
    error_page 404 /error-pages/404.html;
    error_page 413 /error-pages/413.html;
    error_page 500 502 503 504 /error-pages/500.html;
}
```

---

## 9. Development Setup & Debugging

### 9.1 Initial Setup

**Prerequisites:**
```bash
# Required software
- Docker Desktop 4.0+
- Git
- OpenSSL (for SSL certificates)
- 8GB+ RAM (for AI models)
- 10GB+ free disk space
```

**Clone and Setup:**
```bash
# 1. Clone the repository
git clone <repository-url>
cd nsfw-image-recognition

# 2. Create necessary directories
mkdir -p uploads certs

# 3. Set file permissions
chmod +x scripts/*.sh
chmod +x certs/generate-certs.sh

# 4. Generate SSL certificates
./certs/generate-certs.sh

# 5. Configure environment
cp .env.models.example .env.models
# Edit .env.models as needed
```

### 9.2 SSL Certificate Generation

**Automated Certificate Creation:**
```bash
#!/bin/bash
# certs/generate-certs.sh

echo "Generating SSL certificates for development..."

# Generate private key
openssl genrsa -out certs/server.key 2048

# Generate certificate signing request
openssl req -new -key certs/server.key -out certs/server.csr -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"

# Generate self-signed certificate
openssl x509 -req -days 365 -in certs/server.csr -signkey certs/server.key -out certs/server.crt

# Set appropriate permissions
chmod 600 certs/server.key
chmod 644 certs/server.crt

# Cleanup
rm certs/server.csr

echo "SSL certificates generated successfully!"
echo "Certificate: certs/server.crt"
echo "Private Key: certs/server.key"
```

**Manual Certificate Generation:**
```bash
# For custom domains or production use
openssl req -x509 -newkey rsa:4096 -keyout certs/server.key -out certs/server.crt -days 365 -nodes -subj "/C=US/ST=CA/L=San Francisco/O=MyOrg/CN=mydomain.com"
```

### 9.3 Starting Services

**Development Mode:**
```bash
# Start all services
./scripts/start.sh

# Or manually with Docker Compose
docker-compose up -d

# View real-time logs
./scripts/logs.sh

# Or specific service logs
docker-compose logs -f backend
docker-compose logs -f ollama
```

**Production Mode:**
```bash
# Build and start with production optimizations
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Enable log rotation
docker-compose exec backend logrotate /etc/logrotate.conf
```

**Service Verification:**
```bash
# Check service status
docker-compose ps

# Test endpoints
curl -k https://localhost/api/health
curl -k https://localhost/api/models

# Check model availability
docker-compose exec ollama ollama list
```

### 9.4 Debugging Guide

**Backend Debugging:**

**Enable Debug Mode:**
```python
# backend/app.py
app.debug = True
app.config['FLASK_ENV'] = 'development'

# Add detailed logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Common Issues & Solutions:**

**1. Ollama Connection Issues:**
```bash
# Check Ollama service status
docker-compose exec ollama ollama list

# Test direct connection
curl http://localhost:11434/api/tags

# View Ollama logs
docker-compose logs ollama

# Restart Ollama service
docker-compose restart ollama
```

**2. Model Download Problems:**
```bash
# Manually pull models
docker-compose exec ollama ollama pull moondream
docker-compose exec ollama ollama pull llava:7b

# Check available disk space
docker system df
docker volume inspect nsfw-image-recognition_ollama_data
```

**3. File Upload Issues:**
```bash
# Check upload directory permissions
docker-compose exec backend ls -la uploads/

# Verify file size limits
grep -r "client_max_body_size" frontend/nginx.conf
grep -r "MAX_CONTENT_LENGTH" backend/app.py

# Test file upload manually
curl -X POST -F "file=@test.jpg" https://localhost/api/analyze
```

**Frontend Debugging:**

**Browser Developer Tools:**
```javascript
// Enable detailed logging in script.js
const DEBUG = true;

function debugLog(message, data = null) {
    if (DEBUG) {
        console.log(`[DEBUG] ${message}`, data);
    }
}

// Monitor fetch requests
window.addEventListener('fetch', (e) => {
    debugLog('Fetch request:', e.request.url);
});
```

**Network Issues:**
```bash
# Test proxy configuration
curl -v https://localhost/api/health

# Check nginx configuration
docker-compose exec frontend nginx -t

# View nginx access logs
docker-compose logs frontend | grep "GET\|POST"
```

**Performance Monitoring:**

**Resource Usage:**
```bash
# Monitor container resources
docker stats

# Check disk usage
docker system df
docker volume ls

# Memory usage by service
docker-compose exec backend python -c "import psutil; print(f'Memory: {psutil.virtual_memory().percent}%')"
```

**AI Model Performance:**
```bash
# Model response times
curl -w "@curl-format.txt" -X POST -F "file=@test.jpg" https://localhost/api/analyze

# Create curl-format.txt:
echo "
     time_namelookup:  %{time_namelookup}
        time_connect:  %{time_connect}
     time_appconnect:  %{time_appconnect}
    time_pretransfer:  %{time_pretransfer}
       time_redirect:  %{time_redirect}
  time_starttransfer:  %{time_starttransfer}
                     ----------
          time_total:  %{time_total}
" > curl-format.txt
```

### 9.5 Troubleshooting Common Issues

**Issue 1: Container Won't Start**
```bash
# Check for port conflicts
netstat -tulpn | grep :80
netstat -tulpn | grep :5000
netstat -tulpn | grep :11434

# Solution: Kill conflicting processes or change ports
sudo lsof -ti:80 | xargs sudo kill -9
```

**Issue 2: SSL Certificate Errors**
```bash
# Regenerate certificates
rm certs/server.*
./certs/generate-certs.sh

# Trust certificate in browser (Chrome/Safari)
# Go to https://localhost, click "Advanced" -> "Proceed to localhost"

# Or add to system keychain (macOS)
sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain certs/server.crt
```

**Issue 3: AI Model Not Responding**
```bash
# Check model status
docker-compose exec ollama ollama list

# Pull models manually if missing
docker-compose exec ollama ollama pull moondream
docker-compose exec ollama ollama pull llava:7b

# Increase timeout in .env.models
OLLAMA_TIMEOUT=300
```

**Issue 4: Out of Memory Errors**
```bash
# Check available memory
free -h

# Reduce Docker memory usage
docker system prune -f

# Use lighter model only
# Edit .env.models:
OLLAMA_PRIMARY_MODEL=moondream
OLLAMA_FALLBACK_MODEL=moondream
```

**Log Analysis:**
```bash
# Centralized logging
./scripts/logs.sh | grep -i error

# Service-specific debugging
docker-compose logs backend | tail -50
docker-compose logs ollama | grep -i "error\|fail"

# Follow logs in real-time
docker-compose logs -f --tail=100
```

This completes the comprehensive technical documentation for the Image Recognition System. The system provides a robust, scalable solution for AI-powered content moderation with detailed monitoring, debugging, and deployment capabilities.

---

**Quick Start Summary:**
1. `git clone` → `cd nsfw-image-recognition`
2. `./certs/generate-certs.sh`
3. `docker-compose up -d`
4. Open `https://localhost`
5. Upload