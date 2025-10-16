#!/bin/bash
echo "Testing Docker setup..."
echo "Docker version:"
docker --version
echo ""
echo "Docker Compose version:"
docker compose version
echo ""
echo "Checking if Docker daemon is running:"
docker info > /dev/null 2>&1 && echo "Docker is running" || echo "Docker is NOT running"
echo ""
echo "Current containers:"
docker ps -a
echo ""
echo "Attempting to start Redis..."
docker compose up -d redis
echo "Exit code: $?"
