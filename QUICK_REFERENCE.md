# 🚀 Quick Reference - Photo Finder Deployment

## Server Info
- **IP:** 152.42.179.159
- **API:** http://152.42.179.159:8000
- **Docs:** http://152.42.179.159:8000/docs

## 🔑 Essential Commands

### Connect to Server
```bash
ssh root@152.42.179.159
```

### Quick Deploy (Docker)
```bash
cd /home/photoapp/photo-finder/backend
docker-compose up -d
docker-compose exec backend alembic upgrade head
```

### Check Status
```bash
curl http://152.42.179.159:8000/health
docker-compose ps
docker-compose logs -f
```

### Restart Services
```bash
docker-compose restart
systemctl restart nginx
```

## 📱 Android App URLs

### Production
```kotlin
"http://152.42.179.159:8000/api/"
```

### Emulator (localhost)
```kotlin
"http://10.0.2.2:8000/api/"
```

## 📦 Files Updated

✅ `.env.example` - Server IP configured
✅ `docker-compose.yml` - CORS for 152.42.179.159
✅ `DIGITALOCEAN_DEPLOYMENT.md` - Full guide
✅ `SERVER_SETUP.md` - Setup summary
✅ `deploy.sh` - Deployment script
✅ `ApiConfig.kt` - Android app config

## 🎯 Quick Test

```bash
# Health check
curl http://152.42.179.159:8000/health

# Register user
curl -X POST http://152.42.179.159:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"Test1234"}'
```

## 📚 Full Guides

1. **DIGITALOCEAN_DEPLOYMENT.md** - Complete deployment
2. **SERVER_SETUP.md** - Configuration summary
3. **QUICKSTART.md** - Local development

---

**Ready to deploy!** Follow DIGITALOCEAN_DEPLOYMENT.md for step-by-step instructions.
