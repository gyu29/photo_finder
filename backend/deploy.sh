#!/bin/bash

# Photo Finder Backend - DigitalOcean Deployment Script
# Server: 152.42.179.159

set -e

echo "🚀 Photo Finder Backend Deployment Script"
echo "=========================================="
echo ""

# Configuration
SERVER_IP="152.42.179.159"
SERVER_USER="root"
APP_USER="photoapp"
APP_DIR="/home/$APP_USER/photo-finder"
BACKEND_DIR="$APP_DIR/backend"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if SSH key is configured
echo "📋 Checking SSH connection to $SERVER_IP..."
if ssh -o ConnectTimeout=5 -o BatchMode=yes $SERVER_USER@$SERVER_IP exit 2>/dev/null; then
    echo -e "${GREEN}✓ SSH connection successful${NC}"
else
    echo -e "${RED}✗ Cannot connect to server${NC}"
    echo "Please ensure you can SSH to $SERVER_USER@$SERVER_IP"
    exit 1
fi

echo ""
echo "📦 Deploying to DigitalOcean server..."
echo "Server: $SERVER_IP"
echo ""

# Deploy
ssh $SERVER_USER@$SERVER_IP << 'ENDSSH'
set -e

# Update system
echo "📥 Updating system packages..."
apt update -qq

# Install dependencies if needed
if ! command -v python3.11 &> /dev/null; then
    echo "🐍 Installing Python 3.11..."
    apt install -y python3.11 python3.11-venv python3-pip
fi

if ! command -v docker &> /dev/null; then
    echo "🐳 Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    apt install -y docker-compose
    rm get-docker.sh
fi

if ! command -v nginx &> /dev/null; then
    echo "🌐 Installing Nginx..."
    apt install -y nginx
fi

if ! command -v psql &> /dev/null; then
    echo "🐘 Installing PostgreSQL..."
    apt install -y postgresql postgresql-contrib
fi

# Create app user if doesn't exist
if ! id "photoapp" &>/dev/null; then
    echo "👤 Creating app user..."
    adduser --disabled-password --gecos "" photoapp
    usermod -aG sudo photoapp
    usermod -aG docker photoapp
fi

# Clone or update repository
if [ -d "/home/photoapp/photo-finder" ]; then
    echo "📝 Updating repository..."
    cd /home/photoapp/photo-finder
    git pull
else
    echo "📥 Cloning repository..."
    cd /home/photoapp
    # Replace with your actual repository URL
    echo "⚠️  Please clone your repository manually:"
    echo "   cd /home/photoapp"
    echo "   git clone https://github.com/your-username/photo-finder.git"
fi

echo ""
echo -e "\033[0;32m✓ Server prepared!\033[0m"
echo ""
echo "Next steps:"
echo "1. SSH to server: ssh root@152.42.179.159"
echo "2. Follow DIGITALOCEAN_DEPLOYMENT.md for complete setup"
echo "3. Configure .env file with your credentials"
echo "4. Run database migrations"
echo "5. Start the service"
echo ""
ENDSSH

echo ""
echo -e "${GREEN}✓ Deployment preparation complete!${NC}"
echo ""
echo "📚 Next Steps:"
echo "1. SSH to your server:"
echo -e "   ${YELLOW}ssh root@152.42.179.159${NC}"
echo ""
echo "2. Follow the deployment guide:"
echo -e "   ${YELLOW}cat /root/DIGITALOCEAN_DEPLOYMENT.md${NC}"
echo ""
echo "3. Or use Docker Compose:"
echo -e "   ${YELLOW}cd /home/photoapp/photo-finder/backend${NC}"
echo -e "   ${YELLOW}docker-compose up -d${NC}"
echo ""
echo "4. Access your API:"
echo -e "   ${YELLOW}http://152.42.179.159:8000/docs${NC}"
echo ""
