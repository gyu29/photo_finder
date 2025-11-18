# DigitalOcean Deployment Guide - Photo Finder Backend
# Server IP: 152.42.179.159

## Quick Setup

### 1. Connect to Your Server

```bash
ssh root@152.42.179.159
```

### 2. Initial Server Setup

```bash
# Update system
apt update && apt upgrade -y

# Install required packages
apt install -y python3.11 python3.11-venv python3-pip postgresql postgresql-contrib nginx git

# Install Docker (optional, but recommended)
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
apt install -y docker-compose

# Create app user
adduser photoapp
usermod -aG sudo photoapp
usermod -aG docker photoapp
```

### 3. Setup PostgreSQL Database

```bash
# Switch to postgres user
sudo -u postgres psql

# In PostgreSQL prompt:
CREATE DATABASE photo_finder;
CREATE USER photo_admin WITH PASSWORD 'your_secure_password_here';
GRANT ALL PRIVILEGES ON DATABASE photo_finder TO photo_admin;
ALTER DATABASE photo_finder OWNER TO photo_admin;
\q

# Configure PostgreSQL to accept remote connections (if needed)
nano /etc/postgresql/15/main/postgresql.conf
# Change: listen_addresses = 'localhost' to listen_addresses = '*'

nano /etc/postgresql/15/main/pg_hba.conf
# Add: host    all             all             0.0.0.0/0            md5

# Restart PostgreSQL
systemctl restart postgresql
```

### 4. Setup Firewall

```bash
# Allow necessary ports
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw allow 8000/tcp  # FastAPI (temporary for testing)
ufw allow 5432/tcp  # PostgreSQL (be careful with this in production)
ufw enable
```

### 5. Clone Repository

```bash
# Switch to app user
su - photoapp

# Clone your repository
cd /home/photoapp
git clone https://github.com/your-username/photo-finder.git
cd photo-finder/backend
```

### 6. Configure Environment

```bash
# Copy environment file
cp .env.example .env

# Edit with your settings
nano .env
```

Update `.env` with:
```bash
DATABASE_URL=postgresql://photo_admin:your_secure_password_here@localhost:5432/photo_finder
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
S3_BUCKET_NAME=your-s3-bucket
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(64))")
DEBUG=False
CORS_ORIGINS=http://152.42.179.159:8000,http://152.42.179.159,http://10.0.2.2:8080
```

### 7. Install Backend (Option A: Python Virtual Environment)

```bash
# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Test the API
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Access: http://152.42.179.159:8000/docs
```

### 8. Install Backend (Option B: Docker - Recommended)

```bash
# Build and run with Docker Compose
docker-compose up -d

# Check logs
docker-compose logs -f backend

# Run migrations
docker-compose exec backend alembic upgrade head
```

### 9. Setup Nginx Reverse Proxy

```bash
# Exit to root user
exit

# Create Nginx config
nano /etc/nginx/sites-available/photofinder
```

Add this configuration:
```nginx
server {
    listen 80;
    server_name 152.42.179.159;

    client_max_body_size 20M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support (if needed)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    location /api/photos/upload {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        
        # Large file uploads
        client_max_body_size 50M;
        proxy_request_buffering off;
    }
}
```

Enable the site:
```bash
ln -s /etc/nginx/sites-available/photofinder /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx
```

### 10. Setup Systemd Service

```bash
nano /etc/systemd/system/photofinder.service
```

Add:
```ini
[Unit]
Description=Photo Finder FastAPI Backend
After=network.target postgresql.service

[Service]
Type=simple
User=photoapp
Group=photoapp
WorkingDirectory=/home/photoapp/photo-finder/backend
Environment="PATH=/home/photoapp/photo-finder/backend/venv/bin"
ExecStart=/home/photoapp/photo-finder/backend/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 4
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
systemctl daemon-reload
systemctl enable photofinder
systemctl start photofinder
systemctl status photofinder
```

### 11. Setup SSL with Let's Encrypt (Optional but Recommended)

```bash
# Install certbot
apt install -y certbot python3-certbot-nginx

# Get SSL certificate (requires domain name)
# If you have a domain pointing to 152.42.179.159:
certbot --nginx -d yourdomain.com

# Or use IP directly (not recommended for production):
# Just use http://152.42.179.159 for testing
```

## Android App Configuration

Update your Android app's Retrofit base URL:

```kotlin
// In your network configuration
object ApiConfig {
    private const val BASE_URL = "http://152.42.179.159/api/"
    // Or with Nginx: "http://152.42.179.159/api/"
    
    fun getApiService(): ApiService {
        val retrofit = Retrofit.Builder()
            .baseUrl(BASE_URL)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
        return retrofit.create(ApiService::class.java)
    }
}
```

For testing with Android Emulator, use your computer's local IP instead of the server IP.

## Testing the Deployment

### 1. Health Check
```bash
curl http://152.42.179.159:8000/health
# Should return: {"status":"healthy","database":true,...}
```

### 2. API Documentation
Open in browser: `http://152.42.179.159:8000/docs`

### 3. Register a User
```bash
curl -X POST "http://152.42.179.159:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Test1234"
  }'
```

### 4. Upload a Photo
```bash
# Get token from registration response
TOKEN="your_access_token_here"

curl -X POST "http://152.42.179.159:8000/api/photos/upload" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@/path/to/photo.jpg"
```

## Monitoring & Maintenance

### View Logs
```bash
# Systemd service logs
journalctl -u photofinder -f

# Docker logs
docker-compose logs -f

# Nginx logs
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log
```

### Restart Services
```bash
# Systemd
systemctl restart photofinder

# Docker
docker-compose restart

# Nginx
systemctl restart nginx

# PostgreSQL
systemctl restart postgresql
```

### Update Application
```bash
su - photoapp
cd /home/photoapp/photo-finder/backend
git pull
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
exit
systemctl restart photofinder
```

## Security Checklist

- [ ] Change default PostgreSQL password
- [ ] Generate strong JWT secret key
- [ ] Configure firewall (ufw)
- [ ] Use environment variables for secrets
- [ ] Setup SSL/TLS (Let's Encrypt)
- [ ] Disable root SSH login
- [ ] Setup fail2ban for brute force protection
- [ ] Regular backups of database
- [ ] Keep system updated (`apt update && apt upgrade`)
- [ ] Monitor logs for suspicious activity

## Backup Database

```bash
# Backup
pg_dump -h localhost -U photo_admin photo_finder > backup_$(date +%Y%m%d).sql

# Restore
psql -h localhost -U photo_admin photo_finder < backup_20231118.sql
```

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000
# Kill if necessary
kill -9 <PID>
```

### Database Connection Refused
```bash
# Check if PostgreSQL is running
systemctl status postgresql

# Check if it's listening
netstat -tlnp | grep 5432
```

### Nginx 502 Bad Gateway
```bash
# Check if backend is running
systemctl status photofinder
curl http://127.0.0.1:8000/health

# Check Nginx error logs
tail -f /var/log/nginx/error.log
```

### Permission Denied
```bash
# Fix ownership
chown -R photoapp:photoapp /home/photoapp/photo-finder

# Fix execute permissions
chmod +x /home/photoapp/photo-finder/backend/venv/bin/uvicorn
```

## Server Specifications

- **IP Address:** 152.42.179.159
- **OS:** Ubuntu 22.04 LTS (or latest)
- **Provider:** DigitalOcean
- **Services:**
  - FastAPI Backend: Port 8000 (internal) / Port 80 (Nginx)
  - PostgreSQL: Port 5432
  - Redis: Port 6379 (optional)

## Quick Commands Reference

```bash
# Start backend
systemctl start photofinder

# Stop backend
systemctl stop photofinder

# Restart backend
systemctl restart photofinder

# View logs
journalctl -u photofinder -f

# Check status
systemctl status photofinder

# Test API
curl http://152.42.179.159:8000/health

# Access API docs
# http://152.42.179.159:8000/docs
```

## Next Steps

1. Deploy backend to server ✓
2. Configure domain name (optional)
3. Setup SSL certificate
4. Connect Android app
5. Setup monitoring (Grafana/Prometheus)
6. Configure automated backups
7. Setup CI/CD pipeline

## Support

For issues, check:
- Application logs: `journalctl -u photofinder -f`
- Nginx logs: `/var/log/nginx/`
- PostgreSQL logs: `/var/log/postgresql/`
- API health: `http://152.42.179.159:8000/health`
