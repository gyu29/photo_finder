# Backend API Documentation

Base URL: `http://localhost:8000`

## Authentication

All protected endpoints require a Bearer token in the Authorization header:
```
Authorization: Bearer <token>
```

---

## Endpoints

### 1. Authentication

#### Register User
```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": {
    "user_id": "uuid",
    "email": "user@example.com",
    "token": "jwt_token",
    "refresh_token": "refresh_token",
    "expires_at": 1699999999
  }
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response**: Same as register

---

### 2. Photo Management

#### Upload Single Photo
```http
POST /api/photos/upload
Authorization: Bearer <token>
Content-Type: application/json

{
  "user_id": "uuid",
  "photo_id": "uuid",
  "image_base64": "base64_encoded_image",
  "metadata": {
    "original_uri": "content://...",
    "file_size": 1024000,
    "width": 1920,
    "height": 1080,
    "format": "JPEG",
    "timestamp": 1699999999,
    "location_lat": 37.5665,
    "location_lng": 126.9780,
    "location_name": "Seoul",
    "camera_make": "Samsung",
    "camera_model": "Galaxy S21"
  }
}
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": {
    "photo_id": "uuid",
    "embedding_id": "uuid",
    "tags": ["outdoor", "park", "dog"],
    "status": "indexed",
    "message": "Photo indexed successfully"
  }
}
```

#### Upload Batch
```http
POST /api/photos/batch
Authorization: Bearer <token>
Content-Type: application/json

{
  "user_id": "uuid",
  "photos": [
    {
      "photo_id": "uuid1",
      "image_base64": "...",
      "metadata": { ... }
    },
    {
      "photo_id": "uuid2",
      "image_base64": "...",
      "metadata": { ... }
    }
  ]
}
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": {
    "batch_id": "uuid",
    "total": 50,
    "processed": 50,
    "failed": 0,
    "results": [
      {
        "photo_id": "uuid1",
        "embedding_id": "uuid",
        "tags": ["..."],
        "status": "indexed"
      }
    ]
  }
}
```

#### Get Photo
```http
GET /api/photos/{photo_id}
Authorization: Bearer <token>
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": {
    "photo_id": "uuid",
    "embedding_id": "uuid",
    "tags": ["outdoor", "park"],
    "status": "indexed"
  }
}
```

#### Delete Photo
```http
DELETE /api/photos/{photo_id}
Authorization: Bearer <token>
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": null
}
```

#### Get Batch Status
```http
GET /api/photos/status/{batch_id}
Authorization: Bearer <token>
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": {
    "batch_id": "uuid",
    "total": 50,
    "processed": 45,
    "failed": 2,
    "results": [ ... ]
  }
}
```

---

### 3. Search

#### Search Photos
```http
POST /api/search
Authorization: Bearer <token>
Content-Type: application/json

{
  "user_id": "uuid",
  "query": "강아지랑 공원에서 놀던 사진",
  "limit": 20,
  "filters": {
    "start_date": 1640995200,
    "end_date": 1699999999,
    "location_lat": 37.5665,
    "location_lng": 126.9780,
    "location_radius_km": 5.0
  }
}
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": {
    "query": "강아지랑 공원에서 놀던 사진",
    "result_count": 15,
    "search_duration_ms": 234,
    "results": [
      {
        "photo_id": "uuid",
        "similarity_score": 0.92,
        "confidence_percentage": 92,
        "thumbnail_url": "http://...",
        "timestamp": 1699999999,
        "tags": ["dog", "park", "outdoor"]
      }
    ]
  }
}
```

#### Search Similar Photos
```http
POST /api/search/similar/{photo_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "user_id": "uuid",
  "photo_id": "uuid",
  "limit": 20
}
```

**Response**: Same format as search

#### Get Search History
```http
GET /api/search/history?limit=50
Authorization: Bearer <token>
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "query": "강아지랑 공원에서",
      "result_count": 15,
      "created_at": 1699999999
    }
  ]
}
```

#### Get Search Suggestions
```http
GET /api/search/suggestions
Authorization: Bearer <token>
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": [
    "강아지랑 공원에서",
    "작년 생일 파티",
    "해변 일몰",
    "가족 여행 사진"
  ]
}
```

---

### 4. User Management

#### Get User Profile
```http
GET /api/user/profile
Authorization: Bearer <token>
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": {
    "user_id": "uuid",
    "email": "user@example.com",
    "total_photos": 1250,
    "indexed_photos": 1200,
    "storage_used_bytes": 524288000,
    "created_at": 1699999999
  }
}
```

#### Update User Settings
```http
PUT /api/user/settings
Authorization: Bearer <token>
Content-Type: application/json

{
  "language": "ko",
  "processing_mode": "cloud",
  "auto_index_enabled": true,
  "index_on_wifi_only": true,
  "notifications_enabled": true
}
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": {
    "user_id": "uuid",
    "language": "ko",
    "processing_mode": "cloud",
    ...
  }
}
```

#### Get User Stats
```http
GET /api/user/stats
Authorization: Bearer <token>
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": {
    "total_searches": 150,
    "most_common_terms": ["dog", "park", "beach"],
    "photos_added_this_month": 45,
    "storage_breakdown": {
      "photos": 500000000,
      "thumbnails": 24288000
    }
  }
}
```

#### Delete Account
```http
DELETE /api/user/account
Authorization: Bearer <token>
```

**Response (200 OK)**:
```json
{
  "success": true,
  "data": null
}
```

---

## Error Responses

All error responses follow this format:

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message"
  }
}
```

### Common Error Codes

- `UNAUTHORIZED` (401): Invalid or expired token
- `FORBIDDEN` (403): Access denied
- `NOT_FOUND` (404): Resource not found
- `VALIDATION_ERROR` (400): Invalid request data
- `RATE_LIMIT_EXCEEDED` (429): Too many requests
- `INTERNAL_ERROR` (500): Server error
- `SERVICE_UNAVAILABLE` (503): AI service unavailable

---

## Rate Limits

- **Default**: 100 requests per hour per user
- **Search**: 50 requests per hour per user
- **Upload**: 1000 photos per day per user

---

## Image Format Requirements

### Upload
- **Format**: JPEG, PNG
- **Max Size**: 10 MB
- **Encoding**: Base64

### Thumbnail
- **Size**: 256x256 pixels
- **Format**: JPEG
- **Quality**: 80%

---

## Testing the API

### Using cURL

```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}'

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}'

# Search
curl -X POST http://localhost:8000/api/search \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"uuid","query":"dog at park","limit":20}'
```

### Using Postman

1. Import the API collection
2. Set environment variables:
   - `base_url`: http://localhost:8000
   - `token`: Your JWT token
3. Run requests

---

## WebSocket Support (Future)

For real-time indexing progress updates:

```javascript
ws://localhost:8000/ws/indexing/{user_id}

// Message format
{
  "type": "progress",
  "batch_id": "uuid",
  "processed": 45,
  "total": 50,
  "percentage": 90
}
```

---

## Pagination

Endpoints that return lists support pagination:

```http
GET /api/search/history?limit=20&offset=40
```

**Response**:
```json
{
  "success": true,
  "data": {
    "items": [ ... ],
    "total": 150,
    "limit": 20,
    "offset": 40,
    "has_more": true
  }
}
```

---

## Changelog

### v1.0.0 (Initial Release)
- Basic authentication
- Photo upload and indexing
- Text-based search
- Search history

### v1.1.0 (Planned)
- Similar photo search
- Advanced filters
- Batch operations
- Real-time progress updates

---

For questions or issues, contact: dev@photofinder.com
