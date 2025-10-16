# 🐳 Docker Setup Guide

## Problem: Docker is not running

You're seeing this error:
```
❌ Docker is not running. Please start Docker first
```

## Solution: Start Docker

### Option 1: Using systemctl (Most Linux distributions)

```bash
# Start Docker
sudo systemctl start docker

# Enable Docker to start on boot
sudo systemctl enable docker

# Check Docker status
sudo systemctl status docker
```

### Option 2: Using service command

```bash
# Start Docker
sudo service docker start

# Check status
sudo service docker status
```

### Option 3: If Docker isn't installed

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install docker.io docker-compose -y

# Fedora
sudo dnf install docker docker-compose -y

# Arch Linux
sudo pacman -S docker docker-compose

# Start Docker after installation
sudo systemctl start docker
sudo systemctl enable docker
```

### Add your user to docker group (to avoid using sudo)

```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Log out and log back in, or run:
newgrp docker

# Test without sudo
docker ps
```

## Verify Docker is Running

```bash
# This should show running containers (or empty list)
docker ps

# This should show Docker version
docker --version

# This should return "Hello from Docker!"
docker run hello-world
```

## Alternative: Run API Without Docker

If you can't start Docker right now, you can run the API in standalone mode:

```bash
./start_api_standalone.sh
```

**Note**: In standalone mode:
- ❌ No Redis (no caching, no workflow state persistence)
- ❌ No ChromaDB (no vector search)
- ✅ Supabase still works (database operations)
- ✅ API endpoints work
- ✅ Basic workflows work

## Once Docker is Running

```bash
# Start all services
./start_services.sh

# Start API (in another terminal)
./start_api.sh

# Test
curl http://localhost:8000/api/v1/health
```

## Common Docker Issues

### Issue: Permission denied

```bash
# Solution: Add user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

### Issue: Docker daemon not starting

```bash
# Check logs
sudo journalctl -u docker.service

# Restart Docker
sudo systemctl restart docker
```

### Issue: Port already in use

```bash
# Find what's using the port
sudo lsof -i :6379

# Kill the process
sudo kill -9 <PID>
```

## Need Help?

If Docker still won't start:
1. Check your system logs: `sudo journalctl -xe`
2. Verify Docker is installed: `which docker`
3. Try reinstalling Docker
4. Or run in standalone mode: `./start_api_standalone.sh`
