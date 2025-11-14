# CV ATS Analyzer - Deployment Guide

This guide provides step-by-step instructions for deploying the CV ATS Analyzer to a production environment.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Server Setup](#server-setup)
- [Application Deployment](#application-deployment)
- [Web Server Configuration](#web-server-configuration)
- [SSL/TLS Setup](#ssltls-setup)
- [Environment Variables](#environment-variables)
- [Monitoring and Maintenance](#monitoring-and-maintenance)
- [Troubleshooting](#troubleshooting)
- [Security Checklist](#security-checklist)

## Prerequisites

### System Requirements

- **OS**: Ubuntu 22.04 LTS (recommended) or similar Linux distribution
- **Python**: 3.8 or higher
- **RAM**: Minimum 1GB (2GB+ recommended)
- **Disk**: Minimum 5GB free space
- **Network**: Public IP address or domain name

### Required Software

- Python 3.8+
- pip
- Git
- Nginx (web server)
- Supervisor or systemd (process management)
- Certbot (for SSL certificates)

## Server Setup

### 1. Update System Packages

```bash
sudo apt update
sudo apt upgrade -y
```

### 2. Install Required Packages

```bash
# Install Python and pip
sudo apt install python3 python3-pip python3-venv -y

# Install Nginx
sudo apt install nginx -y

# Install Supervisor (process manager)
sudo apt install supervisor -y

# Install Certbot (for SSL)
sudo apt install certbot python3-certbot-nginx -y

# Install Git
sudo apt install git -y
```

### 3. Create Application User

```bash
# Create a dedicated user for the application
sudo adduser --system --group --home /opt/cvanalyzer cvanalyzer

# Switch to the application user
sudo su - cvanalyzer
```

## Application Deployment

### 1. Clone Repository

```bash
# As cvanalyzer user
cd /opt/cvanalyzer
git clone <repository-url> app
cd app
```

### 2. Set Up Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip
```

### 3. Install Dependencies

```bash
# Install production dependencies
pip install -r requirements.txt

# Install Gunicorn (WSGI server)
pip install gunicorn==21.2.0
```

### 4. Configure Environment Variables

```bash
# Create .env file from example
cp .env.example .env

# Edit .env file with production values
nano .env
```

**Important environment variables for production:**

```bash
# Flask Configuration
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=<generate-strong-secret-key>

# Gemini API
GEMINI_API_KEY=<your-api-key>
GEMINI_MODEL=gemini-2.5-flash

# Session Configuration
SESSION_COOKIE_SECURE=True  # Requires HTTPS
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax

# Security
ENABLE_API_TEST=False  # Disable debug endpoints

# Server
HOST=127.0.0.1  # Only accessible via Nginx
PORT=8000
```

**Generate a secure SECRET_KEY:**

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Create Required Directories

```bash
# Create logs directory
mkdir -p logs

# Create uploads directory
mkdir -p uploads

# Set proper permissions
chmod 755 logs uploads
```

### 6. Test the Application

```bash
# Run with Gunicorn to test
gunicorn --bind 127.0.0.1:8000 --workers 4 app:app

# In another terminal, test the health endpoint
curl http://127.0.0.1:8000/health
```

Press `Ctrl+C` to stop the test server.

## Web Server Configuration

### 1. Configure Gunicorn with Supervisor

Create a Supervisor configuration file:

```bash
sudo nano /etc/supervisor/conf.d/cvanalyzer.conf
```

Add the following configuration:

```ini
[program:cvanalyzer]
directory=/opt/cvanalyzer/app
command=/opt/cvanalyzer/app/venv/bin/gunicorn --bind 127.0.0.1:8000 --workers 4 --timeout 120 --access-logfile /opt/cvanalyzer/app/logs/gunicorn-access.log --error-logfile /opt/cvanalyzer/app/logs/gunicorn-error.log app:app
user=cvanalyzer
autostart=true
autorestart=true
stopasgroup=true
killasgroup=true
stderr_logfile=/var/log/supervisor/cvanalyzer.err.log
stdout_logfile=/var/log/supervisor/cvanalyzer.out.log
```

Update Supervisor:

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start cvanalyzer
```

Check status:

```bash
sudo supervisorctl status cvanalyzer
```

### 2. Configure Nginx

Create Nginx configuration:

```bash
sudo nano /etc/nginx/sites-available/cvanalyzer
```

Add the following configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    client_max_body_size 16M;  # Allow 15MB+ uploads

    # Security headers (additional to app headers)
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Logs
    access_log /var/log/nginx/cvanalyzer-access.log;
    error_log /var/log/nginx/cvanalyzer-error.log;

    # Static files
    location /static {
        alias /opt/cvanalyzer/app/static;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # Proxy to Gunicorn
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Timeouts for long-running AI analysis
        proxy_connect_timeout 120s;
        proxy_send_timeout 120s;
        proxy_read_timeout 120s;
    }
}
```

Enable the site:

```bash
# Create symbolic link
sudo ln -s /etc/nginx/sites-available/cvanalyzer /etc/nginx/sites-enabled/

# Test Nginx configuration
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx
```

## SSL/TLS Setup

### 1. Obtain SSL Certificate with Let's Encrypt

```bash
# Stop Nginx temporarily
sudo systemctl stop nginx

# Obtain certificate
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# Follow the prompts
# Select option 2: Redirect HTTP to HTTPS

# Start Nginx
sudo systemctl start nginx
```

### 2. Auto-Renewal Setup

Let's Encrypt certificates expire after 90 days. Set up auto-renewal:

```bash
# Test renewal
sudo certbot renew --dry-run

# Auto-renewal is handled by systemd timer (already configured)
sudo systemctl status certbot.timer
```

### 3. Update Environment Variables for HTTPS

After SSL is configured, update `.env`:

```bash
SESSION_COOKIE_SECURE=True
```

Restart the application:

```bash
sudo supervisorctl restart cvanalyzer
```

## Environment Variables

### Production Environment Variables Reference

```bash
# Flask
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=<64-character-hex-string>

# API
GEMINI_API_KEY=<your-api-key>
GEMINI_MODEL=gemini-2.5-flash

# File Upload
MAX_FILE_SIZE=15728640  # 15MB
ALLOWED_EXTENSIONS=pdf,doc,docx
UPLOAD_FOLDER=uploads

# Session
SESSION_LIFETIME=30
SESSION_COOKIE_SECURE=True
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax

# Rate Limiting
RATE_LIMIT_MAX_REQUESTS=10
RATE_LIMIT_WINDOW=3600

# Logging
LOG_LEVEL=WARNING  # INFO for more verbose logs
LOG_FILE=logs/app.log

# Server
HOST=127.0.0.1
PORT=8000

# Security
ENABLE_API_TEST=False
```

## Monitoring and Maintenance

### 1. Health Check Monitoring

Set up external monitoring for the health endpoint:

```bash
curl https://your-domain.com/health
```

Expected response:
```json
{
  "status": "ok",
  "version": "1.0.0",
  "timestamp": 1234567890,
  "services": {
    "gemini_api": "available"
  }
}
```

### 2. Log Monitoring

Application logs:
```bash
# Application log
tail -f /opt/cvanalyzer/app/logs/app.log

# Gunicorn logs
tail -f /opt/cvanalyzer/app/logs/gunicorn-access.log
tail -f /opt/cvanalyzer/app/logs/gunicorn-error.log

# Nginx logs
sudo tail -f /var/log/nginx/cvanalyzer-access.log
sudo tail -f /var/log/nginx/cvanalyzer-error.log

# Supervisor logs
sudo tail -f /var/log/supervisor/cvanalyzer.out.log
sudo tail -f /var/log/supervisor/cvanalyzer.err.log
```

### 3. Log Rotation

Create log rotation config:

```bash
sudo nano /etc/logrotate.d/cvanalyzer
```

Add:

```
/opt/cvanalyzer/app/logs/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0644 cvanalyzer cvanalyzer
}
```

### 4. Automated Backups

Create backup script:

```bash
sudo nano /opt/cvanalyzer/backup.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/opt/backups/cvanalyzer"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup application code and config
tar -czf $BACKUP_DIR/cvanalyzer_$DATE.tar.gz \
    --exclude='venv' \
    --exclude='uploads' \
    --exclude='*.pyc' \
    --exclude='__pycache__' \
    /opt/cvanalyzer/app

# Backup logs
tar -czf $BACKUP_DIR/logs_$DATE.tar.gz /opt/cvanalyzer/app/logs

# Remove backups older than 30 days
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete
```

Make executable and schedule:

```bash
sudo chmod +x /opt/cvanalyzer/backup.sh

# Add to crontab (daily at 2 AM)
sudo crontab -e
# Add: 0 2 * * * /opt/cvanalyzer/backup.sh
```

### 5. Updates and Maintenance

To update the application:

```bash
# As cvanalyzer user
cd /opt/cvanalyzer/app

# Pull latest changes
git pull

# Activate virtual environment
source venv/bin/activate

# Update dependencies
pip install -r requirements.txt --upgrade

# Exit to root
exit

# Restart application
sudo supervisorctl restart cvanalyzer

# Check status
sudo supervisorctl status cvanalyzer
```

## Troubleshooting

### Application Won't Start

**Check Supervisor logs:**
```bash
sudo tail -f /var/log/supervisor/cvanalyzer.err.log
```

**Check Gunicorn logs:**
```bash
tail -f /opt/cvanalyzer/app/logs/gunicorn-error.log
```

**Common issues:**
- Missing environment variables in `.env`
- Permission issues on directories
- Python dependencies not installed
- Port 8000 already in use

### 502 Bad Gateway

**Causes:**
- Gunicorn not running
- Nginx can't connect to Gunicorn

**Solutions:**
```bash
# Check Gunicorn status
sudo supervisorctl status cvanalyzer

# Restart Gunicorn
sudo supervisorctl restart cvanalyzer

# Check Nginx configuration
sudo nginx -t
```

### High Memory Usage

**Monitor processes:**
```bash
htop
# or
ps aux | grep gunicorn
```

**Reduce Gunicorn workers:**
Edit `/etc/supervisor/conf.d/cvanalyzer.conf` and change `--workers 4` to `--workers 2`.

### Slow Response Times

**Check Gemini API status**
- Verify API key is valid
- Check API quota limits
- Monitor `/health` endpoint

**Optimize Gunicorn:**
- Increase timeout: `--timeout 180`
- Adjust workers based on CPU: `(2 x CPU cores) + 1`

## Security Checklist

### Pre-Deployment

- [ ] Strong `SECRET_KEY` generated and set
- [ ] `FLASK_DEBUG=False` in production
- [ ] `ENABLE_API_TEST=False` in production
- [ ] Gemini API key stored securely in environment variables
- [ ] All passwords and secrets removed from code
- [ ] `.env` file not in version control (.gitignore)
- [ ] File upload limits configured (15MB)
- [ ] Rate limiting enabled (10 req/hour)

### Post-Deployment

- [ ] HTTPS/SSL configured and working
- [ ] `SESSION_COOKIE_SECURE=True` enabled
- [ ] Security headers verified (check with security headers checker)
- [ ] Firewall configured (allow only 80, 443, SSH)
- [ ] SSH key authentication enabled (disable password auth)
- [ ] Regular security updates enabled
- [ ] Log monitoring configured
- [ ] Backup strategy implemented
- [ ] Health check endpoint monitored
- [ ] Error tracking configured

### Firewall Configuration

```bash
# Enable UFW firewall
sudo ufw enable

# Allow SSH
sudo ufw allow ssh

# Allow HTTP and HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Check status
sudo ufw status
```

### Security Headers Verification

Test security headers:
```bash
curl -I https://your-domain.com
```

Should include:
- `Content-Security-Policy`
- `X-Frame-Options`
- `X-Content-Type-Options`
- `Strict-Transport-Security`
- `Referrer-Policy`

## Performance Optimization

### Gunicorn Workers

Calculate optimal workers:
```bash
# Formula: (2 x CPU cores) + 1
nproc  # Check CPU cores
# Example: 2 cores = (2 x 2) + 1 = 5 workers
```

### Nginx Caching

Add to Nginx config for static files:

```nginx
location /static {
    alias /opt/cvanalyzer/app/static;
    expires 30d;
    add_header Cache-Control "public, immutable";

    # Enable gzip compression
    gzip on;
    gzip_types text/css application/javascript;
}
```

### Database Consideration (Future)

Currently uses filesystem sessions. For high traffic, consider:
- Redis for session storage
- PostgreSQL for analysis history
- Celery for async tasks

## Scaling Considerations

### Horizontal Scaling

For multiple servers:
1. Use load balancer (Nginx, HAProxy, AWS ALB)
2. Shared session storage (Redis)
3. Shared file storage (S3, NFS)
4. Multiple Gunicorn instances

### Vertical Scaling

- Increase server resources (CPU, RAM)
- Increase Gunicorn workers
- Optimize Gemini API usage
- Cache frequently accessed data

## Support and Resources

- [Flask Deployment Documentation](https://flask.palletsprojects.com/en/3.0.x/deploying/)
- [Gunicorn Documentation](https://docs.gunicorn.org/)
- [Nginx Documentation](https://nginx.org/en/docs/)
- [Let's Encrypt](https://letsencrypt.org/)
- [UFW Firewall](https://help.ubuntu.com/community/UFW)

---

**Version**: 1.0.0
**Last Updated**: 2025-11-14
