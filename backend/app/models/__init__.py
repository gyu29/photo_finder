from sqlalchemy import Column, String, Integer, BigInteger, Float, DateTime, Boolean, JSON, Text, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import uuid


def generate_uuid():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    subscription_tier = Column(String(50), default="free")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    photos = relationship("Photo", back_populates="user", cascade="all, delete-orphan")
    search_history = relationship("SearchHistory", back_populates="user", cascade="all, delete-orphan")
    settings = relationship("UserSettings", back_populates="user", uselist=False, cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_user_email', 'email'),
        Index('idx_user_created_at', 'created_at'),
    )


class Photo(Base):
    __tablename__ = "photos"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Storage
    s3_key = Column(String(500), nullable=False)  # S3 object key
    thumbnail_s3_key = Column(String(500), nullable=True)
    original_uri = Column(Text, nullable=False)  # Original device URI (for reference)
    
    # File info
    file_size = Column(BigInteger, nullable=False)
    width = Column(Integer, nullable=False)
    height = Column(Integer, nullable=False)
    format = Column(String(20), nullable=False)
    
    # Metadata
    timestamp = Column(DateTime(timezone=True), nullable=False)
    location_lat = Column(Float, nullable=True)
    location_lng = Column(Float, nullable=True)
    location_name = Column(String(255), nullable=True)
    camera_make = Column(String(100), nullable=True)
    camera_model = Column(String(100), nullable=True)
    
    # AI Generated
    tags = Column(JSON, default=list)  # List of strings
    embedding_id = Column(String(255), nullable=True, index=True)
    
    # Status
    indexed_at = Column(DateTime(timezone=True), nullable=True)
    indexing_status = Column(String(20), default="pending")  # pending, processing, indexed, failed
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="photos")
    analytics = relationship("PhotoAnalytics", back_populates="photo", uselist=False, cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_photo_user_id', 'user_id'),
        Index('idx_photo_timestamp', 'timestamp'),
        Index('idx_photo_location', 'location_lat', 'location_lng'),
        Index('idx_photo_user_timestamp', 'user_id', 'timestamp'),
        Index('idx_photo_status', 'indexing_status'),
        Index('idx_photo_embedding', 'embedding_id'),
    )


class SearchHistory(Base):
    __tablename__ = "search_history"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    query = Column(Text, nullable=False)
    result_count = Column(Integer, nullable=False)
    selected_photo_id = Column(String, ForeignKey("photos.id", ondelete="SET NULL"), nullable=True)
    search_duration_ms = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="search_history")
    
    # Indexes
    __table_args__ = (
        Index('idx_search_user_id', 'user_id'),
        Index('idx_search_created_at', 'created_at'),
        Index('idx_search_user_created', 'user_id', 'created_at'),
    )


class PhotoAnalytics(Base):
    __tablename__ = "photo_analytics"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    photo_id = Column(String, ForeignKey("photos.id", ondelete="CASCADE"), unique=True, nullable=False)
    view_count = Column(Integer, default=0)
    search_hit_count = Column(Integer, default=0)
    selected_count = Column(Integer, default=0)
    last_viewed_at = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    photo = relationship("Photo", back_populates="analytics")
    
    # Indexes
    __table_args__ = (
        Index('idx_analytics_photo_id', 'photo_id'),
        Index('idx_analytics_search_hits', 'search_hit_count'),
    )


class UserSettings(Base):
    __tablename__ = "user_settings"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # Settings
    language = Column(String(10), default="auto")  # auto, ko, en
    processing_mode = Column(String(20), default="cloud")  # cloud, on-device
    auto_index_enabled = Column(Boolean, default=True)
    index_on_wifi_only = Column(Boolean, default=True)
    index_on_charging_only = Column(Boolean, default=False)
    notifications_enabled = Column(Boolean, default=True)
    dark_mode_enabled = Column(Boolean, nullable=True)  # null = system
    
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="settings")
    
    # Indexes
    __table_args__ = (
        Index('idx_settings_user_id', 'user_id'),
    )


class IndexingJob(Base):
    __tablename__ = "indexing_jobs"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    batch_id = Column(String(255), nullable=False, index=True)
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    total_photos = Column(Integer, nullable=False)
    processed_photos = Column(Integer, default=0)
    failed_photos = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Indexes
    __table_args__ = (
        Index('idx_job_user_id', 'user_id'),
        Index('idx_job_batch_id', 'batch_id'),
        Index('idx_job_status', 'status'),
        Index('idx_job_user_status', 'user_id', 'status'),
    )
