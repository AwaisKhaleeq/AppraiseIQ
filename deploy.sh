#!/bin/bash

# 1. Set variables
DOCKER_IMAGE="${DOCKERHUB_USERNAME}/mlops-house-price:latest"

echo "🚀 Starting Deployment..."

# 2. Pull the latest image from Docker Hub
echo "📥 Pulling latest image: $DOCKER_IMAGE"
docker pull $DOCKER_IMAGE

# 3. Stop and remove existing containers defined in docker-compose.yml
# This ensures we don't have port conflicts and the new version starts clean
echo "🛑 Stopping old containers..."
docker-compose down

# 4. Start the new container in detached mode
echo "🏗️ Starting new container..."
docker-compose up -d

# 5. Clean up unused images to save disk space on EC2
echo "🧹 Cleaning up old images..."
docker image prune -f

echo "✅ Deployment Successful!"
docker ps | grep ml-api-service
