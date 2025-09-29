from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import base64
import json
import requests
from PIL import Image
import io
import time
import logging
import ssl

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
OLLAMA_URL = "http://ollama:11434"
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

# SSL Certificate configuration
CA_BUNDLE_PATH = '/app/certs/ca.pem'
if os.path.exists(CA_BUNDLE_PATH):
    os.environ['REQUESTS_CA_BUNDLE'] = CA_BUNDLE_PATH
    os.environ['SSL_CERT_FILE'] = CA_BUNDLE_PATH
    os.environ['CURL_CA_BUNDLE'] = CA_BUNDLE_PATH
    logger.info(f"Using custom CA bundle: {CA_BUNDLE_PATH}")
else:
    logger.warning("Custom CA bundle not found, using system defaults")

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def wait_for_ollama():
    """Wait for Ollama service to be ready."""
    max_retries = 30
    for i in range(max_retries):
        try:
            # Use custom CA bundle if available
            verify_ssl = CA_BUNDLE_PATH if os.path.exists(CA_BUNDLE_PATH) else True
            response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5, verify=verify_ssl)
            if response.status_code == 200:
                logger.info("Ollama service is ready")
                return True
        except requests.RequestException as e:
            logger.info(f"Waiting for Ollama service... ({i+1}/{max_retries}) - {e}")
            time.sleep(2)
    
    logger.error("Ollama service is not available")
    return False

def check_models_ready():
    """Check if models are ready by checking the readiness flag and verifying models exist."""
    try:
        # Check if the readiness flag exists (created by ollama-entrypoint.sh)
        readiness_flag = '/tmp/ollama_models_ready'
        if not os.path.exists(readiness_flag):
            logger.info("Models are still being downloaded/loaded...")
            return False
        
        # Also verify that models actually exist in Ollama
        verify_ssl = CA_BUNDLE_PATH if os.path.exists(CA_BUNDLE_PATH) else True
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5, verify=verify_ssl)
        if response.status_code == 200:
            models = response.json().get('models', [])
            if len(models) > 0:
                logger.info(f"Models are ready. Available models: {[m.get('name', '') for m in models]}")
                return True
            else:
                logger.info("Ollama is running but no models are available yet")
                return False
        else:
            return False
    except Exception as e:
        logger.info(f"Error checking model readiness: {e}")
        return False

def ensure_model_available():
    """Ensure the vision model is available in Ollama."""
    try:
        # Check if moondream model is available (faster alternative to llava)
        verify_ssl = CA_BUNDLE_PATH if os.path.exists(CA_BUNDLE_PATH) else True
        response = requests.get(f"{OLLAMA_URL}/api/tags", verify=verify_ssl)
        if response.status_code == 200:
            models = response.json().get('models', [])
            moondream_available = any('moondream' in model.get('name', '') for model in models)
            llava_available = any('llava' in model.get('name', '') for model in models)
            
            if moondream_available:
                logger.info("moondream model is available (using faster model)")
                return True
            elif llava_available:
                logger.info("llava model is available")
                return True
            else:
                logger.info("Pulling moondream model (faster alternative)...")
                # Pull the smaller, faster model
                pull_response = requests.post(
                    f"{OLLAMA_URL}/api/pull",
                    json={"name": "moondream"},
                    verify=verify_ssl,
                    timeout=300  # 5 minutes for model download
                )
                if pull_response.status_code == 200:
                    logger.info("Successfully pulled moondream model")
                    return True
    except Exception as e:
        logger.error(f"Error ensuring model availability: {e}")
    
    return False

def analyze_image_with_llm(image_path):
    """Analyze image using Ollama LLM with vision capabilities."""
    try:
        # Read and encode image
        with open(image_path, "rb") as image_file:
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
        
        # Determine which model to use (prefer faster moondream)
        verify_ssl = CA_BUNDLE_PATH if os.path.exists(CA_BUNDLE_PATH) else True
        models_response = requests.get(f"{OLLAMA_URL}/api/tags", verify=verify_ssl)
        
        model_name = "llava:7b"  # default fallback
        if models_response.status_code == 200:
            models = models_response.json().get('models', [])
            if any('moondream' in model.get('name', '') for model in models):
                model_name = "moondream"
                logger.info("Using moondream model for faster analysis")
            elif any('llava' in model.get('name', '') for model in models):
                model_name = "llava:7b"
                logger.info("Using llava model for analysis")
        
        # Prepare the prompt for content moderation and object detection
        prompt = """
        Analyze this image carefully and provide a detailed JSON response with the following structure:
        {
            "objects_detected": ["list of objects you can identify in the image"],
            "content_analysis": {
                "contains_firearms": boolean,
                "contains_weapons": boolean,
                "contains_sexual_content": boolean,
                "contains_nudity": boolean,
                "contains_violence": boolean,
                "contains_drugs": boolean,
                "contains_sensitive_content": boolean
            },
            "safety_assessment": {
                "is_safe": boolean,
                "risk_level": "low|medium|high",
                "reasons": ["list of reasons for the safety assessment"]
            },
            "description": "Brief description of what you see in the image"
        }
        
        Be thorough in your analysis and err on the side of caution for safety assessments.
        """
        
        # Make request to Ollama
        payload = {
            "model": model_name,
            "prompt": prompt,
            "images": [image_data],
            "stream": False
        }
        
        verify_ssl = CA_BUNDLE_PATH if os.path.exists(CA_BUNDLE_PATH) else True
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json=payload,
            timeout=180,  # Increased timeout to 3 minutes
            verify=verify_ssl
        )
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get('response', '')
            
            # Try to extract JSON from the response
            try:
                # Find JSON in the response
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}') + 1
                if start_idx != -1 and end_idx != 0:
                    json_str = response_text[start_idx:end_idx]
                    analysis_result = json.loads(json_str)
                    return analysis_result
                else:
                    # Fallback: create structured response from text
                    return create_fallback_response(response_text)
            except json.JSONDecodeError:
                # Fallback: create structured response from text
                return create_fallback_response(response_text)
        else:
            logger.error(f"Ollama API error: {response.status_code} - {response.text}")
            return create_error_response("LLM analysis failed")
            
    except Exception as e:
        logger.error(f"Error analyzing image: {e}")
        return create_error_response(f"Analysis error: {str(e)}")

def create_fallback_response(text):
    """Create a structured response when JSON parsing fails."""
    # Simple keyword-based analysis as fallback
    text_lower = text.lower()
    
    # Check for potentially sensitive content
    sensitive_keywords = ['gun', 'weapon', 'firearm', 'knife', 'nude', 'naked', 'sexual', 'violence', 'drug']
    contains_sensitive = any(keyword in text_lower for keyword in sensitive_keywords)
    
    return {
        "objects_detected": ["Analysis performed - see description"],
        "content_analysis": {
            "contains_firearms": "gun" in text_lower or "firearm" in text_lower,
            "contains_weapons": "weapon" in text_lower or "knife" in text_lower,
            "contains_sexual_content": "sexual" in text_lower,
            "contains_nudity": "nude" in text_lower or "naked" in text_lower,
            "contains_violence": "violence" in text_lower,
            "contains_drugs": "drug" in text_lower,
            "contains_sensitive_content": contains_sensitive
        },
        "safety_assessment": {
            "is_safe": not contains_sensitive,
            "risk_level": "high" if contains_sensitive else "low",
            "reasons": ["Keyword-based analysis performed"] if contains_sensitive else []
        },
        "description": text[:500] + "..." if len(text) > 500 else text
    }

def create_error_response(error_message):
    """Create an error response structure."""
    return {
        "objects_detected": [],
        "content_analysis": {
            "contains_firearms": False,
            "contains_weapons": False,
            "contains_sexual_content": False,
            "contains_nudity": False,
            "contains_violence": False,
            "contains_drugs": False,
            "contains_sensitive_content": False
        },
        "safety_assessment": {
            "is_safe": False,
            "risk_level": "unknown",
            "reasons": [error_message]
        },
        "description": f"Error: {error_message}"
    }

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "image-recognition-backend"})

@app.route('/status', methods=['GET'])
def ollama_status():
    """Check the status of the Ollama service and model readiness."""
    if not wait_for_ollama():
        return jsonify({
            "status": "offline", 
            "message": "Ollama service is not responding"
        }), 503
    
    if not check_models_ready():
        return jsonify({
            "status": "loading", 
            "message": "Ollama is online but models are still loading. Please wait..."
        }), 202  # 202 Accepted - processing
    
    return jsonify({
        "status": "ready", 
        "message": "Ollama is online and models are ready"
    })

@app.route('/analyze', methods=['POST'])
def analyze_image():
    """Analyze uploaded image for objects and content moderation."""
    
    # First check if Ollama and models are ready
    if not wait_for_ollama():
        return jsonify({"error": "Ollama service is not available"}), 503
    
    if not check_models_ready():
        return jsonify({"error": "Models are still loading. Please wait and try again."}), 503
    
    # Check if file is in request
    if 'image' not in request.files:
        return jsonify({"error": "No image file provided"}), 400
    
    file = request.files['image']
    
    # Check if file is selected
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    # Check file size
    if request.content_length > MAX_FILE_SIZE:
        return jsonify({"error": "File too large. Maximum size is 16MB"}), 413
    
    if file and allowed_file(file.filename):
        try:
            # Validate image
            image = Image.open(file.stream)
            image.verify()
            
            # Reset file pointer and save
            file.seek(0)
            filename = f"temp_{int(time.time())}_{file.filename}"
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)
            
            # Analyze image
            logger.info(f"Starting image analysis for file: {filename}")
            analysis_result = analyze_image_with_llm(filepath)
            
            # Clean up temporary file
            try:
                os.remove(filepath)
            except OSError:
                pass
            
            logger.info("Image analysis completed successfully")
            return jsonify({
                "success": True,
                "analysis": analysis_result,
                "timestamp": int(time.time())
            })
            
        except Exception as e:
            logger.error(f"Error processing image: {e}")
            return jsonify({"error": f"Error processing image: {str(e)}"}), 500
    else:
        return jsonify({"error": "Invalid file type. Allowed: PNG, JPG, JPEG, GIF, BMP, WebP"}), 400

@app.route('/models', methods=['GET'])
def get_available_models():
    """Get list of available models from Ollama."""
    try:
        verify_ssl = CA_BUNDLE_PATH if os.path.exists(CA_BUNDLE_PATH) else True
        response = requests.get(f"{OLLAMA_URL}/api/tags", verify=verify_ssl)
        if response.status_code == 200:
            return jsonify(response.json())
        else:
            return jsonify({"error": "Failed to fetch models"}), 500
    except Exception as e:
        return jsonify({"error": f"Error fetching models: {str(e)}"}), 500

if __name__ == '__main__':
    logger.info("Starting Image Recognition Backend Service")
    
    # Note: We don't wait for models during startup anymore
    # The status endpoint will handle checking for model readiness
    # This allows the backend to start faster and show loading states in the UI
    
    logger.info("Backend service started. Models will be checked on-demand via /status endpoint.")
    app.run(host='0.0.0.0', port=5000, debug=True)
