#!/bin/bash

# 1. Set variables (passed from GitHub Actions)
USERNAME=$1
DOCKER_IMAGE="${USERNAME}/mlops-house-price:latest"

echo "🚀 Starting Deployment..."

# 2. Pull the latest image
echo "📥 Pulling latest image: $DOCKER_IMAGE"
docker pull $DOCKER_IMAGE

# 3. Stop and remove existing containers
echo "🛑 Stopping old containers..."
# We use 'docker-compose' with a fallback to 'docker compose'
if command -v docker-compose &> /dev/null
then
    docker-compose down
else
    docker compose down
fi

# 4. Start the new container
echo "🏗️ Starting new container..."
if command -v docker-compose &> /dev/null
then
    DOCKERHUB_USERNAME=$USERNAME docker-compose up -d
else
    DOCKERHUB_USERNAME=$USERNAME docker compose up -d
fi

# 5. Clean up
echo "扫 Cleaning up old images..."
docker image prune -f

echo "✅ Deployment Successful!"
