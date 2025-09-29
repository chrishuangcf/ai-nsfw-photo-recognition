#!/bin/bash

echo "🛑 Stopping AI Image Recognition Service..."
echo "======================================"

# Stop all services
docker-compose down

echo ""
echo "✅ All services stopped successfully!"
echo ""
echo "💡 To start again, run: ./start.sh"
echo "🗑️  To remove all data (including downloaded models): docker-compose down -v"
