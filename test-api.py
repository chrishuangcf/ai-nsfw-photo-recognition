#!/usr/bin/env python3
"""
Test script to debug the API endpoint issue
"""
import requests
import time

def test_api():
    base_url = "http://localhost:8080/api"
    
    print("Testing API endpoints...")
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        print(f"Health endpoint: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"Health endpoint error: {e}")
    
    # Test models endpoint
    try:
        response = requests.get(f"{base_url}/models", timeout=10)
        print(f"Models endpoint: {response.status_code}")
        if response.status_code == 200:
            models = response.json()
            print(f"Available models: {[m['name'] for m in models.get('models', [])]}")
    except Exception as e:
        print(f"Models endpoint error: {e}")
    
    # Test analyze endpoint with existing image
    image_path = "./uploads/temp_1752779520_IMG_6109.jpeg"
    try:
        print(f"Testing analyze endpoint with {image_path}...")
        with open(image_path, 'rb') as f:
            files = {'image': f}
            start_time = time.time()
            response = requests.post(f"{base_url}/analyze", files=files, timeout=300)
            elapsed = time.time() - start_time
            
            print(f"Analyze endpoint: {response.status_code} (took {elapsed:.1f}s)")
            
            if response.status_code == 200:
                result = response.json()
                print(f"Success: {result.get('success')}")
                if result.get('analysis'):
                    analysis = result['analysis']
                    print(f"Objects: {analysis.get('objects_detected', [])}")
                    print(f"Safe: {analysis.get('safety_assessment', {}).get('is_safe')}")
            else:
                print(f"Error response: {response.text}")
                
    except Exception as e:
        print(f"Analyze endpoint error: {e}")

if __name__ == "__main__":
    test_api()
