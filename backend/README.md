# Photo Finder Backend - Production Ready

FastAPI backend server for AI-powered photo search with PostgreSQL, CLIP, and FAISS.

## Architecture

```
Backend (FastAPI + PostgreSQL + FAISS)
├── PostgreSQL (AWS RDS) - User data, photo metadata
├── S3 (AWS) - Image storage
├── FAISS - Vector embeddings
└── CLIP Model - AI image/text embeddings
```

## Features

- ✅ JWT Authentication with refresh tokens
- ✅ PostgreSQL database (not local SQLite)
- ✅ Password hashing with bcrypt
- ✅ AWS S3 for image storage
- ✅ CLIP model for embeddings
- ✅ FAISS vector search
- ✅ Rate limiting
- ✅ CORS configuration
- ✅ Environment-based configuration
- ✅ SQL injection prevention
- ✅ Secure session management

## Prerequisites

- Python 3.9+
- PostgreSQL 14+ (AWS RDS recommended)
- AWS Account (for S3)
- 4GB+ RAM (for CLIP model)

## Quick Start

```bash
# Clone and navigate
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your database and AWS credentials

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Configuration
│   ├── database.py          # Database setup
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── api/                 # API endpoints
│   ├── services/            # Business logic
│   ├── core/                # Security, auth
│   └── utils/               # Utilities
├── alembic/                 # Database migrations
├── tests/                   # Unit tests
├── requirements.txt         # Dependencies
├── .env.example            # Environment template
└── README.md               # This file
```

## Environment Variables

See `.env.example` for all required variables:
- Database connection
- AWS credentials
- JWT secrets
- API configuration

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Deployment

See `DEPLOYMENT.md` for AWS deployment instructions.

## Security

- Passwords hashed with bcrypt
- JWT tokens with expiration
- Rate limiting enabled
- SQL injection prevention
- CORS properly configured
- Environment variables for secrets

## License

MIT
