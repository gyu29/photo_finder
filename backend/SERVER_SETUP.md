# Photo Finder - DigitalOcean Server Setup Summary

## 🌐 Server Information

- **Provider:** DigitalOcean
- **Server IP:** `152.42.179.159`
- **OS:** Ubuntu (Latest LTS)
- **API Endpoint:** `http://152.42.179.159:8000`
- **API Documentation:** `http://152.42.179.159:8000/docs`

## ✅ Configuration Complete

### Backend Files Updated:

1. ✅ **`.env.example`** - Updated with server IP
   - Database URL configured for server
   - CORS origins include server IP
   - Server hostname added to allowed hosts

2. ✅ **`docker-compose.yml`** - Created with server-specific CORS
   - PostgreSQL, Redis, and FastAPI services
   - Correct CORS origins for DigitalOcean server
   - Production-ready configuration

3. ✅ **`DIGITALOCEAN_DEPLOYMENT.md`** - Complete deployment guide
   - Step-by-step server setup
   - PostgreSQL configuration
   - Nginx reverse proxy setup
   - Systemd service configuration
   - SSL/TLS setup instructions
   - Troubleshooting guide

4. ✅ **`deploy.sh`** - Automated deployment script
   - SSH connection test
   - Dependency installation
   - Service configuration

### Android App Files Created:

1. ✅ **`ApiConfig.kt`** - Retrofit configuration
   - Production URL: `http://152.42.179.159:8000/api/`
   - Development URL: `http://10.0.2.2:8000/api/` (Emulator)
   - Toggle between production/development

## 🚀 Quick Deployment Steps

### 1. Connect to Server
```bash
ssh root@152.42.179.159
```

### 2. Install Dependencies
```bash
apt update && apt upgrade -y
apt install -y python3.11 python3-pip postgresql nginx docker.io docker-compose git
```

### 3. Setup PostgreSQL
```bash
sudo -u postgres psql
CREATE DATABASE photo_finder;
CREATE USER photo_admin WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE photo_finder TO photo_admin;
\q
```

### 4. Clone & Configure
```bash
git clone https://github.com/your-username/photo-finder.git
cd photo-finder/backend
cp .env.example .env
nano .env  # Add your credentials
```

### 5. Deploy with Docker
```bash
docker-compose up -d
docker-compose exec backend alembic upgrade head
```

### 6. Setup Nginx
```bash
# Follow DIGITALOCEAN_DEPLOYMENT.md for Nginx configuration
```

## 📱 Android App Configuration

Update your Retrofit base URL to use the server:

```kotlin
// In ApiConfig.kt (already created)
private const val PRODUCTION_URL = "http://152.42.179.159:8000/api/"
private const val USE_PRODUCTION = true
```

For Android Emulator testing, use:
- Emulator: `http://10.0.2.2:8000/api/`
- Physical Device (same network): `http://152.42.179.159:8000/api/`

## 🔒 Security Checklist

- [ ] Change PostgreSQL default password
- [ ] Generate strong JWT secret (64+ characters)
- [ ] Configure firewall (ufw)
- [ ] Setup SSL certificate (Let's Encrypt)
- [ ] Disable root SSH login
- [ ] Setup fail2ban
- [ ] Configure automated backups
- [ ] Update CORS origins to specific domains
- [ ] Use environment variables for all secrets

## 🧪 Testing Endpoints

### Health Check
```bash
curl http://152.42.179.159:8000/health
```

### API Documentation
Open in browser: `http://152.42.179.159:8000/docs`

### Register User
```bash
curl -X POST "http://152.42.179.159:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test1234"}'
```

### Upload Photo
```bash
TOKEN="your_access_token"
curl -X POST "http://152.42.179.159:8000/api/photos/upload" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@photo.jpg"
```

## 📊 Port Configuration

| Service | Port | Access |
|---------|------|--------|
| FastAPI Backend | 8000 | Public (or via Nginx on port 80) |
| PostgreSQL | 5432 | Localhost only (secure) |
| Redis | 6379 | Localhost only |
| Nginx | 80/443 | Public |

## 🔧 Useful Commands

```bash
# View backend logs
docker-compose logs -f backend

# Restart services
docker-compose restart

# Stop services
docker-compose down

# Backup database
pg_dump -h localhost -U photo_admin photo_finder > backup.sql

# Check API status
curl http://152.42.179.159:8000/health
```

## 📚 Documentation Files

1. **DIGITALOCEAN_DEPLOYMENT.md** - Full deployment guide
2. **DEPLOYMENT.md** - AWS deployment (alternative)
3. **QUICKSTART.md** - Local development setup
4. **README.md** - Main backend documentation

## 🎯 Next Steps

1. ✅ Server prepared with IP: 152.42.179.159
2. ⏳ Deploy backend to server
3. ⏳ Configure environment variables
4. ⏳ Run database migrations
5. ⏳ Test API endpoints
6. ⏳ Connect Android app
7. ⏳ Setup SSL certificate (optional but recommended)
8. ⏳ Configure monitoring & backups

## 💡 Tips

- **Android Emulator:** Use `10.0.2.2:8000` to access host machine
- **Physical Device:** Ensure device is on same network as your computer
- **Production:** Use domain name with SSL instead of IP
- **Security:** Always use HTTPS in production
- **Backups:** Setup automated daily database backups
- **Monitoring:** Consider tools like Grafana, Prometheus, or DataDog

## 🆘 Troubleshooting

### Cannot connect from Android app
1. Check server firewall: `ufw status`
2. Ensure port 8000 is open: `ufw allow 8000/tcp`
3. Verify backend is running: `docker-compose ps`
4. Check logs: `docker-compose logs backend`

### Database connection errors
1. Check PostgreSQL is running: `systemctl status postgresql`
2. Verify credentials in `.env` file
3. Check PostgreSQL logs: `/var/log/postgresql/`

### CORS errors
1. Verify CORS_ORIGINS in `.env` includes your app's origin
2. Restart backend after changing CORS settings
3. Check browser console for specific CORS error

## 📞 Support

For detailed deployment instructions, refer to:
- `DIGITALOCEAN_DEPLOYMENT.md` - Complete deployment guide
- `QUICKSTART.md` - Quick local setup
- API Docs: `http://152.42.179.159:8000/docs`

---

**Server Ready!** 🚀

Your backend is configured for deployment to: **152.42.179.159**
