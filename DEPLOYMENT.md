# 🚀 Deployment Guide - Arbitek Bot

Complete deployment instructions for various platforms.

## 📋 Pre-Deployment Checklist

- [ ] All environment variables configured
- [ ] Supabase database schema applied
- [ ] API keys obtained (Novita, Supabase)
- [ ] JWT secret generated
- [ ] Redis instance available
- [ ] Docker installed (for containerized deployment)
- [ ] Tests passing locally

## 🐳 Docker Deployment

### Single Container

```bash
# Build image
docker build -t arbitek-bot:latest .

# Run container
docker run -d \
  --name arbitek-bot \
  -p 8000:8000 \
  --env-file .env \
  arbitek-bot:latest
```

### Docker Compose (Full Stack)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Restart specific service
docker-compose restart api
```

## ☁️ Railway Deployment

### Setup

1. **Install Railway CLI**
```bash
npm install -g @railway/cli
railway login
```

2. **Initialize Project**
```bash
cd arbitek-bot
railway init
```

3. **Add Services**
```bash
# Add Redis
railway add redis

# Link to project
railway link
```

4. **Set Environment Variables**
```bash
railway variables set NOVITA_API_KEY=your_key
railway variables set SUPABASE_URL=your_url
railway variables set SUPABASE_KEY=your_key
railway variables set JWT_SECRET_KEY=your_secret
```

5. **Deploy**
```bash
railway up
```

### Railway Configuration

Create `railway.json`:
```json
{
  "build": {
    "builder": "DOCKERFILE",
    "dockerfilePath": "Dockerfile"
  },
  "deploy": {
    "startCommand": "uvicorn arbitek.api.app:app --host 0.0.0.0 --port $PORT",
    "healthcheckPath": "/api/v1/health",
    "healthcheckTimeout": 100,
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

## 🌐 AWS Deployment

### ECS (Elastic Container Service)

1. **Push to ECR**
```bash
# Authenticate
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-1.amazonaws.com

# Build and tag
docker build -t arbitek-bot .
docker tag arbitek-bot:latest <account>.dkr.ecr.us-east-1.amazonaws.com/arbitek-bot:latest

# Push
docker push <account>.dkr.ecr.us-east-1.amazonaws.com/arbitek-bot:latest
```

2. **Create Task Definition**
```json
{
  "family": "arbitek-bot",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "containerDefinitions": [
    {
      "name": "arbitek-bot",
      "image": "<account>.dkr.ecr.us-east-1.amazonaws.com/arbitek-bot:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "API_HOST", "value": "0.0.0.0"},
        {"name": "API_PORT", "value": "8000"}
      ],
      "secrets": [
        {"name": "NOVITA_API_KEY", "valueFrom": "arn:aws:secretsmanager:..."},
        {"name": "SUPABASE_KEY", "valueFrom": "arn:aws:secretsmanager:..."}
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/arbitek-bot",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

3. **Create Service**
```bash
aws ecs create-service \
  --cluster arbitek-cluster \
  --service-name arbitek-bot \
  --task-definition arbitek-bot \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"
```

### EC2 (Traditional)

```bash
# SSH into EC2 instance
ssh -i key.pem ec2-user@<instance-ip>

# Install Docker
sudo yum update -y
sudo yum install docker -y
sudo service docker start

# Clone repository
git clone <your-repo>
cd arbitek-bot

# Setup environment
cp .env.example .env
nano .env  # Edit with your credentials

# Run with Docker Compose
sudo docker-compose up -d
```

## 🔵 Azure Deployment

### Container Instances

```bash
# Login
az login

# Create resource group
az group create --name arbitek-rg --location eastus

# Create container
az container create \
  --resource-group arbitek-rg \
  --name arbitek-bot \
  --image <your-registry>/arbitek-bot:latest \
  --dns-name-label arbitek-bot \
  --ports 8000 \
  --environment-variables \
    API_HOST=0.0.0.0 \
    API_PORT=8000 \
  --secure-environment-variables \
    NOVITA_API_KEY=<key> \
    SUPABASE_KEY=<key>
```

## 🟢 Google Cloud Platform

### Cloud Run

```bash
# Build and push to GCR
gcloud builds submit --tag gcr.io/<project-id>/arbitek-bot

# Deploy
gcloud run deploy arbitek-bot \
  --image gcr.io/<project-id>/arbitek-bot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars API_HOST=0.0.0.0,API_PORT=8080 \
  --set-secrets NOVITA_API_KEY=novita-key:latest,SUPABASE_KEY=supabase-key:latest
```

## 🔧 Kubernetes Deployment

### Deployment YAML

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: arbitek-bot
spec:
  replicas: 3
  selector:
    matchLabels:
      app: arbitek-bot
  template:
    metadata:
      labels:
        app: arbitek-bot
    spec:
      containers:
      - name: arbitek-bot
        image: arbitek-bot:latest
        ports:
        - containerPort: 8000
        env:
        - name: API_HOST
          value: "0.0.0.0"
        - name: API_PORT
          value: "8000"
        envFrom:
        - secretRef:
            name: arbitek-secrets
        livenessProbe:
          httpGet:
            path: /api/v1/health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/v1/health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: arbitek-bot-service
spec:
  selector:
    app: arbitek-bot
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

### Deploy to Kubernetes

```bash
# Create secrets
kubectl create secret generic arbitek-secrets \
  --from-literal=NOVITA_API_KEY=<key> \
  --from-literal=SUPABASE_KEY=<key> \
  --from-literal=JWT_SECRET_KEY=<secret>

# Apply deployment
kubectl apply -f k8s-deployment.yaml

# Check status
kubectl get pods
kubectl get services

# View logs
kubectl logs -f deployment/arbitek-bot
```

## 🔐 Environment Variables Management

### Production Secrets

**Never commit secrets to git!**

Use secret management services:
- **Railway**: Built-in secrets
- **AWS**: Secrets Manager / Parameter Store
- **Azure**: Key Vault
- **GCP**: Secret Manager
- **Kubernetes**: Secrets

### Required Variables

```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=false

# External Services
NOVITA_API_KEY=<required>
SUPABASE_URL=<required>
SUPABASE_KEY=<required>
REDIS_URL=<required>

# Security
JWT_SECRET_KEY=<required>
JWT_ALGORITHM=HS256

# Optional
SLACK_WEBHOOK_URL=<optional>
ALERT_EMAIL=<optional>
LOG_LEVEL=INFO
```

### Generate Secrets

```bash
# JWT Secret
python -c "import secrets; print(secrets.token_urlsafe(32))"

# API Key
python -c "import secrets; print('ak_' + secrets.token_urlsafe(32))"
```

## 📊 Monitoring Setup

### Prometheus

```yaml
# prometheus-config.yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'arbitek-bot'
    static_configs:
      - targets: ['arbitek-bot:8000']
    metrics_path: '/metrics'
```

### Grafana

1. Add Prometheus data source
2. Import dashboard from `config/grafana-dashboard.json`
3. Configure alerts

### Log Aggregation

**CloudWatch (AWS)**
```bash
aws logs create-log-group --log-group-name /arbitek-bot
```

**Stackdriver (GCP)**
```bash
gcloud logging write arbitek-bot "Application started"
```

## 🔄 CI/CD Pipeline

### GitHub Actions

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy Arbitek Bot

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt
      - run: pytest tests/

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Deploy to Railway
        env:
          RAILWAY_TOKEN: ${{ secrets.RAILWAY_TOKEN }}
        run: |
          npm install -g @railway/cli
          railway up
```

## 🧪 Post-Deployment Testing

```bash
# Health check
curl https://your-domain.com/api/v1/health

# Submit test task
curl -X POST https://your-domain.com/api/v1/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "task_type": "test",
    "input_data": {"test": true}
  }'

# Check metrics
curl https://your-domain.com/metrics
```

## 🔍 Troubleshooting

### Container won't start
```bash
# Check logs
docker logs arbitek-bot

# Inspect container
docker inspect arbitek-bot

# Check environment
docker exec arbitek-bot env
```

### Database connection issues
```bash
# Test Supabase connection
curl https://your-project.supabase.co/rest/v1/

# Test Redis
redis-cli -h <redis-host> ping
```

### High memory usage
```bash
# Monitor resources
docker stats arbitek-bot

# Adjust container limits
docker run --memory="2g" --cpus="1.5" arbitek-bot
```

## 📈 Scaling

### Horizontal Scaling

```bash
# Docker Compose
docker-compose up -d --scale api=3

# Kubernetes
kubectl scale deployment arbitek-bot --replicas=5

# Railway
# Use dashboard to adjust replicas
```

### Load Balancing

- Use Nginx/Traefik for Docker
- Use ALB/ELB for AWS
- Use Cloud Load Balancer for GCP
- Built-in for Kubernetes

## 🔄 Updates & Rollbacks

### Rolling Update

```bash
# Build new version
docker build -t arbitek-bot:v2 .

# Deploy
docker-compose up -d

# Kubernetes
kubectl set image deployment/arbitek-bot arbitek-bot=arbitek-bot:v2
```

### Rollback

```bash
# Docker Compose
docker-compose down
docker-compose up -d

# Kubernetes
kubectl rollout undo deployment/arbitek-bot
```

## 📞 Support

For deployment issues:
- Check logs first
- Review environment variables
- Verify network connectivity
- Consult platform-specific documentation

---

**Happy Deploying! 🚀**
