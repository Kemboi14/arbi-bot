# 🚀 Arbitek Bot - System Control Scripts

Simple scripts to manage your entire Arbitek Bot system.

## 📋 Available Scripts

### 1. **start_system.sh** - Start Everything
Starts all services in the correct order:
- Docker services (Redis, ChromaDB, Prometheus, Grafana)
- FastAPI server

```bash
./start_system.sh
```

### 2. **stop_system.sh** - Stop Everything
Gracefully stops all services:
- API server
- All Docker containers

```bash
./stop_system.sh
```

### 3. **check_system.sh** - Check Status
Shows the status of all services and health checks:

```bash
./check_system.sh
```

## 🎯 Quick Start

```bash
# Start the system
./start_system.sh

# Check if everything is running
./check_system.sh

# Stop when done
./stop_system.sh
```

## 📊 Service URLs (After Starting)

- **API Documentation**: http://localhost:8000/docs
- **API Health**: http://localhost:8000/api/v1/health
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)
- **ChromaDB API**: http://localhost:8001/api/v1

## 📝 View Logs

```bash
# API logs
tail -f api.log

# Docker services logs
docker-compose -f docker-compose.simple.yml logs -f

# Specific service
docker logs arbitek-redis -f
```

## 🔄 Restart System

```bash
./stop_system.sh && ./start_system.sh
```

## ⚠️ Troubleshooting

If services don't start:

1. **Check if ports are in use**:
   ```bash
   lsof -i :8000  # API
   lsof -i :9090  # Prometheus
   lsof -i :3000  # Grafana
   ```

2. **View error logs**:
   ```bash
   cat api.log
   docker-compose -f docker-compose.simple.yml logs
   ```

3. **Restart Docker**:
   ```bash
   docker-compose -f docker-compose.simple.yml down
   docker-compose -f docker-compose.simple.yml up -d
   ```

## 📦 Requirements

- Python 3.11+ with venv activated
- Docker and Docker Compose
- .env file configured

---

**That's it!** Three simple scripts to control your entire system. 🎉
