#!/bin/bash

# Model Management Script for Image Recognition Service
# This script helps manage Ollama models for the image recognition service

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if docker compose is available
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed or not in PATH"
        exit 1
    fi
    
    if ! docker compose version &> /dev/null; then
        print_error "Docker Compose is not available"
        exit 1
    fi
}

# Check if services are running
check_services() {
    if ! docker compose ps | grep -q "ollama.*Up"; then
        print_error "Ollama service is not running. Start with: docker compose up -d"
        exit 1
    fi
}

# List available models
list_models() {
    print_info "Listing available models..."
    docker compose exec ollama ollama list
}

# Pull a specific model
pull_model() {
    local model=$1
    if [ -z "$model" ]; then
        print_error "Model name is required"
        echo "Usage: $0 pull <model_name>"
        echo "Examples:"
        echo "  $0 pull moondream"
        echo "  $0 pull llava:7b"
        echo "  $0 pull llava:13b"
        exit 1
    fi
    
    print_info "Pulling model: $model"
    docker compose exec ollama ollama pull "$model"
    print_success "Model $model pulled successfully"
}

# Remove a specific model
remove_model() {
    local model=$1
    if [ -z "$model" ]; then
        print_error "Model name is required"
        echo "Usage: $0 remove <model_name>"
        exit 1
    fi
    
    print_warning "Removing model: $model"
    read -p "Are you sure? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker compose exec ollama ollama rm "$model"
        print_success "Model $model removed successfully"
    else
        print_info "Operation cancelled"
    fi
}

# Show model sizes and system usage
show_usage() {
    print_info "Model storage usage:"
    docker compose exec ollama du -sh /root/.ollama/models/* 2>/dev/null || echo "No models found"
    
    print_info "Docker volume usage:"
    docker system df
}

# Recommended model setup
setup_recommended() {
    print_info "Setting up recommended models for image recognition..."
    print_info "This will pull: moondream (fast, 1.7GB) and llava:7b (accurate, 4.7GB)"
    
    read -p "Continue? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        pull_model "moondream"
        pull_model "llava:7b"
        print_success "Recommended model setup completed!"
    else
        print_info "Operation cancelled"
    fi
}

# Show help
show_help() {
    echo "Model Management Script for Image Recognition Service"
    echo ""
    echo "Usage: $0 [command] [options]"
    echo ""
    echo "Commands:"
    echo "  list                 List all available models"
    echo "  pull <model>         Pull a specific model"
    echo "  remove <model>       Remove a specific model"
    echo "  usage                Show disk usage information"
    echo "  setup                Setup recommended models"
    echo "  help                 Show this help message"
    echo ""
    echo "Available Models:"
    echo "  moondream           Fast, lightweight (1.7GB) - Recommended for speed"
    echo "  llava:7b            Balanced accuracy/speed (4.7GB) - Recommended for quality"
    echo "  llava:13b           High accuracy, slower (8GB+) - For best results"
    echo ""
    echo "Examples:"
    echo "  $0 list"
    echo "  $0 pull moondream"
    echo "  $0 remove llava:7b"
    echo "  $0 setup"
}

# Main script logic
main() {
    check_docker
    
    case "${1:-help}" in
        "list"|"ls")
            check_services
            list_models
            ;;
        "pull")
            check_services
            pull_model "$2"
            ;;
        "remove"|"rm")
            check_services
            remove_model "$2"
            ;;
        "usage"|"du")
            check_services
            show_usage
            ;;
        "setup")
            check_services
            setup_recommended
            ;;
        "help"|"-h"|"--help"|*)
            show_help
            ;;
    esac
}

main "$@"
