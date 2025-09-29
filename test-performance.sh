#!/bin/bash

echo "🧪 Testing AI Image Analysis Performance"
echo "========================================"

echo "📊 Available Models:"
docker compose exec ollama ollama list

echo ""
echo "🔍 Backend Health Check:"
curl -s http://localhost:5000/health | python3 -m json.tool

echo ""
echo "📝 Model API Response:"
curl -s http://localhost:5000/models | python3 -m json.tool

echo ""
echo "🌐 Frontend Access:"
echo "   Open: http://localhost:8080"
echo ""
echo "⚡ Performance Improvements Applied:"
echo "   ✅ Using moondream model (1.7GB vs 4.7GB llava)"
echo "   ✅ Increased timeout to 3 minutes" 
echo "   ✅ Better error handling and user feedback"
echo "   ✅ Dynamic model selection (fastest available)"
echo ""
echo "💡 Expected Analysis Time:"
echo "   • Small images (< 1MB): 15-30 seconds"
echo "   • Medium images (1-5MB): 30-60 seconds" 
echo "   • Large images (5-16MB): 60-120 seconds"
echo ""
echo "Try uploading an image at: http://localhost:8080"
