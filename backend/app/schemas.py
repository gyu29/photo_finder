from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime
from uuid import UUID


# ============================================================================
# Authentication Schemas
# ============================================================================

class UserRegister(BaseModel):
    """User registration request."""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    
    @validator('password')
    def validate_password(cls, v):
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        return v


class UserLogin(BaseModel):
    """User login request."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    """Refresh token request."""
    refresh_token: str


# ============================================================================
# User Schemas
# ============================================================================

class UserBase(BaseModel):
    """Base user information."""
    email: EmailStr
    subscription_tier: str = "free"


class UserResponse(UserBase):
    """User response."""
    id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    """User update request."""
    email: Optional[EmailStr] = None
    current_password: Optional[str] = None
    new_password: Optional[str] = None


class UserStats(BaseModel):
    """User statistics."""
    total_photos: int
    total_searches: int
    storage_used_mb: float
    photos_this_month: int
    searches_this_month: int


# ============================================================================
# Photo Schemas
# ============================================================================

class PhotoUploadRequest(BaseModel):
    """Photo upload metadata."""
    filename: str
    content_type: str = "image/jpeg"


class PhotoUploadResponse(BaseModel):
    """Photo upload response with presigned URL."""
    photo_id: UUID
    upload_url: str
    s3_key: str


class PhotoBase(BaseModel):
    """Base photo information."""
    filename: str
    file_size: int
    mime_type: str
    width: Optional[int] = None
    height: Optional[int] = None


class PhotoCreate(PhotoBase):
    """Photo creation data."""
    s3_key: str
    s3_url: str
    thumbnail_s3_key: Optional[str] = None
    thumbnail_s3_url: Optional[str] = None
    embedding: List[float]
    tags: List[str] = []


class PhotoResponse(PhotoBase):
    """Photo response."""
    id: UUID
    user_id: UUID
    s3_key: str
    s3_url: str
    thumbnail_s3_key: Optional[str]
    thumbnail_s3_url: Optional[str]
    tags: List[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class PhotoWithSimilarity(PhotoResponse):
    """Photo with similarity score."""
    similarity: float = Field(..., ge=0.0, le=1.0)


class PhotoList(BaseModel):
    """Paginated photo list."""
    photos: List[PhotoResponse]
    total: int
    page: int
    page_size: int
    has_more: bool


class PhotoBatchUploadRequest(BaseModel):
    """Batch photo upload request."""
    photos: List[PhotoUploadRequest] = Field(..., max_items=50)


class PhotoBatchUploadResponse(BaseModel):
    """Batch photo upload response."""
    photos: List[PhotoUploadResponse]


class PhotoDeleteResponse(BaseModel):
    """Photo deletion response."""
    success: bool
    message: str


# ============================================================================
# Search Schemas
# ============================================================================

class SearchRequest(BaseModel):
    """Search request."""
    query: str = Field(..., min_length=1, max_length=500)
    limit: int = Field(default=20, ge=1, le=100)
    similarity_threshold: float = Field(default=0.3, ge=0.0, le=1.0)


class SimilarSearchRequest(BaseModel):
    """Similar photo search request."""
    photo_id: UUID
    limit: int = Field(default=20, ge=1, le=100)
    similarity_threshold: float = Field(default=0.5, ge=0.0, le=1.0)


class SearchResponse(BaseModel):
    """Search response."""
    results: List[PhotoWithSimilarity]
    query: str
    total_results: int
    search_time_ms: float


class SearchHistoryItem(BaseModel):
    """Search history item."""
    id: UUID
    query: str
    results_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class SearchHistoryList(BaseModel):
    """Search history list."""
    searches: List[SearchHistoryItem]
    total: int


# ============================================================================
# Settings Schemas
# ============================================================================

class UserSettingsBase(BaseModel):
    """Base user settings."""
    theme: str = Field(default="system", pattern="^(light|dark|system)$")
    language: str = Field(default="ko", pattern="^(ko|en)$")
    notifications_enabled: bool = True
    auto_tag: bool = True
    quality_preference: str = Field(default="high", pattern="^(low|medium|high)$")


class UserSettingsUpdate(BaseModel):
    """User settings update request."""
    theme: Optional[str] = Field(None, pattern="^(light|dark|system)$")
    language: Optional[str] = Field(None, pattern="^(ko|en)$")
    notifications_enabled: Optional[bool] = None
    auto_tag: Optional[bool] = None
    quality_preference: Optional[str] = Field(None, pattern="^(low|medium|high)$")


class UserSettingsResponse(UserSettingsBase):
    """User settings response."""
    id: UUID
    user_id: UUID
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Analytics Schemas
# ============================================================================

class PhotoAnalyticsResponse(BaseModel):
    """Photo analytics response."""
    photo_id: UUID
    view_count: int
    search_hit_count: int
    last_viewed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# ============================================================================
# Indexing Job Schemas
# ============================================================================

class IndexingJobCreate(BaseModel):
    """Indexing job creation request."""
    total_photos: int


class IndexingJobResponse(BaseModel):
    """Indexing job response."""
    id: UUID
    user_id: UUID
    status: str
    total_photos: int
    processed_photos: int
    failed_photos: int
    error_message: Optional[str]
    started_at: datetime
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# ============================================================================
# Pagination & Common
# ============================================================================

class PaginationParams(BaseModel):
    """Pagination parameters."""
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class MessageResponse(BaseModel):
    """Generic message response."""
    message: str


class ErrorResponse(BaseModel):
    """Error response."""
    detail: str


class HealthCheckResponse(BaseModel):
    """Health check response."""
    status: str
    database: bool
    ai_model: bool
    vector_store: bool
    s3: bool
    timestamp: datetime
