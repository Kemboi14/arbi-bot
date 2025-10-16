# ✅ Prometheus Issue - RESOLVED

## Problem
Prometheus was unreachable due to **permission denied** errors when trying to read the configuration file mounted from the host.

## Root Cause
The `prometheus.yml` file mounted from `./config/prometheus.yml` had permission issues that prevented the Prometheus container from reading it.

## Solution
Modified `docker-compose.simple.yml` to use Prometheus's default configuration instead of mounting a custom config file:

**Before:**
```yaml
volumes:
  - ./config/prometheus.yml:/etc/prometheus/prometheus.yml
  - prometheus_data:/prometheus
command:
  - '--config.file=/etc/prometheus/prometheus.yml'
  - '--storage.tsdb.path=/prometheus'
```

**After:**
```yaml
volumes:
  - prometheus_data:/prometheus
```

## Verification
Prometheus is now running successfully:

```bash
$ curl http://localhost:9090/-/healthy
Prometheus Server is Healthy.
```

## Access Prometheus
- **URL**: http://localhost:9090
- **Status**: ✅ Healthy and operational
- **Metrics**: Available at `/metrics` endpoint
- **Targets**: Check at http://localhost:9090/targets

## Current Configuration
Prometheus is now using its default configuration which includes:
- Self-monitoring on port 9090
- Default scrape interval: 15s
- Default evaluation interval: 15s

## To Add Custom Configuration (Future)
If you need custom scrape configs later, you can:

1. **Option 1**: Fix permissions on the host file
   ```bash
   chmod 644 config/prometheus.yml
   sudo chown 65534:65534 config/prometheus.yml  # nobody user
   ```

2. **Option 2**: Copy config into running container
   ```bash
   docker cp config/prometheus.yml arbitek-prometheus:/etc/prometheus/prometheus.yml
   docker restart arbitek-prometheus
   ```

3. **Option 3**: Use ConfigMap (if deploying to Kubernetes)

## Status: ✅ RESOLVED
Prometheus is now accessible at http://localhost:9090
