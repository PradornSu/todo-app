# Production Deployment Guide

## Architecture

```
Internet (Port 80)
    ↓
Nginx (Reverse Proxy)
    ↓
Gunicorn (1 worker on port 8000)
    ↓
Flask App
```

## Components

### 1. Gunicorn (WSGI Application Server)
- **Config**: `/etc/systemd/system/todo-app.service`
- **Workers**: 1 (for in-memory storage compatibility)
- **Bind**: `127.0.0.1:8000`
- **Auto-restart**: Yes (RestartSec=10s)

### 2. Nginx (Reverse Proxy)
- **Config**: `/etc/nginx/sites-available/todo-app`
- **Listen**: Port 80
- **Server**: srv1453923.hstgr.cloud

### 3. Systemd Service
- **Name**: `todo-app`
- **Enabled**: Yes (auto-start on boot)
- **Restart Policy**: Always, with 10s restart delay

## Running Commands

```bash
# Start service
systemctl start todo-app

# Stop service
systemctl stop todo-app

# Check status
systemctl status todo-app

# View logs
journalctl -u todo-app -f

# Reload nginx
systemctl reload nginx
```

## Deployment Status

✅ All components configured and tested
✅ App running on port 80 via Nginx
✅ Gunicorn handling requests from Nginx
✅ Systemd auto-restart enabled
✅ All endpoints functional
✅ Static files serving correctly

## Access

- **Web**: http://srv1453923.hstgr.cloud
- **API**: http://srv1453923.hstgr.cloud/api/todos
