#!/bin/bash

echo "🚀 Starting AI Image Recognition Service..."
echo "======================================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose and try again."
    exit 1
fi

echo "✅ Docker is running"
echo "📦 Building and starting containers..."

# Build and start services
docker-compose up -d --build

echo ""
echo "⏳ Waiting for services to start..."
sleep 10

# Check service status
echo ""
echo "📊 Service Status:"
docker-compose ps

echo ""
echo "🔍 Checking backend health..."

# Wait for backend to be ready
for i in {1..30}; do
    if curl -f http://localhost:5000/health > /dev/null 2>&1; then
        echo "✅ Backend is ready!"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "⚠️  Backend took too long to start. Check logs with: docker-compose logs backend"
    else
        echo "⏳ Waiting for backend... ($i/30)"
        sleep 2
    fi
done

echo ""
echo "🤖 Checking if LLaVA model is available..."

# Check if model is available or needs to be downloaded
if ! docker-compose exec -T ollama ollama list | grep -q "llava"; then
    echo "📥 LLaVA model not found. Downloading..."
    echo "⚠️  This may take several minutes on first run..."
    docker-compose exec -T ollama ollama pull llava:7b
    echo "✅ Model download complete!"
else
    echo "✅ LLaVA model is available!"
fi

echo ""
echo "🎉 AI Image Recognition Service is ready!"
echo "======================================"
echo ""
echo "🌐 Access the application at: http://localhost:8080"
echo "🔧 Backend API available at: http://localhost:5000"
echo "🤖 Ollama service at: http://localhost:11434"
echo ""
echo "📋 Useful commands:"
echo "  - View logs: docker-compose logs -f"
echo "  - Stop services: docker-compose down"
echo "  - Restart: docker-compose restart"
echo ""
echo "🆘 If you encounter issues:"
echo "  - Check logs: docker-compose logs"
echo "  - Restart services: docker-compose restart"
echo "  - Full reset: docker-compose down && docker-compose up -d"
