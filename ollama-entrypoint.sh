#!/bin/bash

# Copy custom certificates to system certificate store
if [ -f "/etc/ssl/certs/custom/ca.pem" ]; then
    echo "Installing custom root CA certificate..."
    cp /etc/ssl/certs/custom/ca.pem /usr/local/share/ca-certificates/ca.crt
    update-ca-certificates
    echo "Custom certificates installed successfully"
fi

# Set environment variables for SSL
export SSL_CERT_FILE=/etc/ssl/certs/custom/ca.pem
export REQUESTS_CA_BUNDLE=/etc/ssl/certs/custom/ca.pem
export CURL_CA_BUNDLE=/etc/ssl/certs/custom/ca.pem

# Function to pull models automatically
pull_models() {
    echo "Starting automatic model pulling..."
    
    # Remove any existing readiness flag
    rm -f /tmp/ollama_models_ready
    
    # Default models to pull (can be overridden by environment variables)
    MODELS_TO_PULL=${OLLAMA_MODELS:-"moondream"}
    
    # Start Ollama in background for model pulling
    /bin/ollama serve &
    OLLAMA_PID=$!
    
    # Wait for Ollama to be ready
    echo "Waiting for Ollama service to be ready..."
    for i in {1..30}; do
        if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
            echo "Ollama service is ready!"
            break
        fi
        echo "Waiting... ($i/30)"
        sleep 2
    done
    
    # Pull each model
    IFS=',' read -ra MODEL_ARRAY <<< "$MODELS_TO_PULL"
    for model in "${MODEL_ARRAY[@]}"; do
        model=$(echo "$model" | xargs) # trim whitespace
        if [ ! -z "$model" ]; then
            echo "Checking if model '$model' exists..."
            if ! /bin/ollama list | grep -q "$model"; then
                echo "Pulling model: $model (this may take several minutes)..."
                /bin/ollama pull "$model"
                if [ $? -eq 0 ]; then
                    echo "Successfully pulled model: $model"
                else
                    echo "Failed to pull model: $model"
                fi
            else
                echo "Model '$model' already exists, skipping download"
            fi
        fi
    done
    
    echo "Model pulling completed!"
    
    # Create readiness flag to indicate models are ready
    echo "Creating readiness flag..."
    touch /tmp/ollama_models_ready
    echo "$(date): Models ready" > /tmp/ollama_models_ready
    
    # Stop the background Ollama process
    kill $OLLAMA_PID 2>/dev/null || true
    wait $OLLAMA_PID 2>/dev/null || true
}

# Check if auto-pull is enabled (default: true)
AUTO_PULL_MODELS=${AUTO_PULL_MODELS:-"true"}

if [ "$AUTO_PULL_MODELS" = "true" ]; then
    pull_models
else
    echo "Automatic model pulling is disabled"
fi

# Start Ollama service
echo "Starting Ollama service..."
exec /bin/ollama serve
