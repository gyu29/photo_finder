from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import datetime
import base64
import io
from PIL import Image

from app.database import get_db
from app.models import User, Photo, PhotoAnalytics
from app.schemas import (
    PhotoUploadRequest,
    PhotoUploadResponse,
    PhotoResponse,
    PhotoList,
    PhotoBatchUploadRequest,
    PhotoBatchUploadResponse,
    PhotoDeleteResponse,
    PaginationParams,
    PhotoAnalyticsResponse
)
from app.core.security import get_current_user
from app.services.s3_service import get_s3_service
from app.services.ai_service import get_ai_service
from app.services.vector_store import get_vector_store

router = APIRouter(prefix="/photos", tags=["Photos"])


@router.post("/upload-url", response_model=PhotoUploadResponse, status_code=status.HTTP_200_OK)
async def get_upload_url(
    request: PhotoUploadRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a presigned URL for direct photo upload to S3.
    
    - **filename**: Original filename
    - **content_type**: MIME type (e.g., image/jpeg)
    """
    s3_service = get_s3_service()
    
    # Extract file extension
    file_extension = request.filename.rsplit('.', 1)[-1].lower()
    if file_extension not in ['jpg', 'jpeg', 'png', 'webp']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Use JPG, PNG, or WebP."
        )
    
    # Create photo record
    new_photo = Photo(
        user_id=current_user.id,
        filename=request.filename,
        file_size=0,  # Will be updated after upload
        mime_type=request.content_type,
        s3_key="",  # Placeholder
        s3_url=""   # Placeholder
    )
    db.add(new_photo)
    db.commit()
    db.refresh(new_photo)
    
    # Generate presigned URL
    s3_key, upload_url = s3_service.get_presigned_upload_url(
        user_id=str(current_user.id),
        file_extension=file_extension,
        content_type=request.content_type
    )
    
    # Update photo record with S3 key
    new_photo.s3_key = s3_key
    new_photo.s3_url = f"https://{s3_service.bucket_name}.s3.amazonaws.com/{s3_key}"
    db.commit()
    
    return PhotoUploadResponse(
        photo_id=new_photo.id,
        upload_url=upload_url,
        s3_key=s3_key
    )


@router.post("/upload", response_model=PhotoResponse, status_code=status.HTTP_201_CREATED)
async def upload_photo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload a photo directly (server-side upload).
    
    - **file**: Image file (JPG, PNG, or WebP)
    """
    # Validate file type
    if not file.content_type or not file.content_type.startswith('image/'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be an image"
        )
    
    # Read file
    file_content = await file.read()
    file_size = len(file_content)
    
    # Validate file size (20MB limit)
    if file_size > 20 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File size exceeds 20MB limit"
        )
    
    # Extract file extension
    file_extension = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else 'jpg'
    
    # Upload to S3
    s3_service = get_s3_service()
    file_stream = io.BytesIO(file_content)
    s3_key, s3_url = s3_service.upload_photo(
        file=file_stream,
        user_id=str(current_user.id),
        file_extension=file_extension,
        content_type=file.content_type
    )
    
    # Get image dimensions
    try:
        image = Image.open(io.BytesIO(file_content))
        width, height = image.size
    except Exception:
        width, height = None, None
    
    # Generate AI embedding and tags
    ai_service = get_ai_service()
    image_base64 = base64.b64encode(file_content).decode('utf-8')
    embedding = ai_service.get_image_embedding(image_base64)
    tags = ai_service.generate_tags(image_base64)
    
    # Create photo record
    new_photo = Photo(
        user_id=current_user.id,
        filename=file.filename,
        file_size=file_size,
        mime_type=file.content_type,
        width=width,
        height=height,
        s3_key=s3_key,
        s3_url=s3_url,
        embedding=embedding.tolist(),
        tags=tags
    )
    db.add(new_photo)
    db.commit()
    db.refresh(new_photo)
    
    # Add to vector store
    vector_store = get_vector_store()
    vector_store.add(str(new_photo.id), embedding)
    
    # Create analytics record
    analytics = PhotoAnalytics(
        photo_id=new_photo.id,
        view_count=0,
        search_hit_count=0
    )
    db.add(analytics)
    db.commit()
    
    return PhotoResponse(
        id=new_photo.id,
        user_id=new_photo.user_id,
        filename=new_photo.filename,
        file_size=new_photo.file_size,
        mime_type=new_photo.mime_type,
        width=new_photo.width,
        height=new_photo.height,
        s3_key=new_photo.s3_key,
        s3_url=new_photo.s3_url,
        thumbnail_s3_key=new_photo.thumbnail_s3_key,
        thumbnail_s3_url=new_photo.thumbnail_s3_url,
        tags=new_photo.tags or [],
        created_at=new_photo.created_at
    )


@router.get("", response_model=PhotoList)
async def list_photos(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List user's photos with pagination.
    
    - **page**: Page number (default 1)
    - **page_size**: Items per page (default 20, max 100)
    """
    # Calculate offset
    offset = (page - 1) * page_size
    
    # Get photos
    photos_query = db.query(Photo).filter(Photo.user_id == current_user.id)
    total = photos_query.count()
    photos = photos_query.order_by(Photo.created_at.desc()).offset(offset).limit(page_size).all()
    
    # Convert to response
    photo_responses = [
        PhotoResponse(
            id=photo.id,
            user_id=photo.user_id,
            filename=photo.filename,
            file_size=photo.file_size,
            mime_type=photo.mime_type,
            width=photo.width,
            height=photo.height,
            s3_key=photo.s3_key,
            s3_url=photo.s3_url,
            thumbnail_s3_key=photo.thumbnail_s3_key,
            thumbnail_s3_url=photo.thumbnail_s3_url,
            tags=photo.tags or [],
            created_at=photo.created_at
        )
        for photo in photos
    ]
    
    return PhotoList(
        photos=photo_responses,
        total=total,
        page=page,
        page_size=page_size,
        has_more=offset + page_size < total
    )


@router.get("/{photo_id}", response_model=PhotoResponse)
async def get_photo(
    photo_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific photo by ID.
    
    - **photo_id**: Photo UUID
    """
    photo = db.query(Photo).filter(
        Photo.id == photo_id,
        Photo.user_id == current_user.id
    ).first()
    
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo not found"
        )
    
    # Update view count
    analytics = db.query(PhotoAnalytics).filter(PhotoAnalytics.photo_id == photo_id).first()
    if analytics:
        analytics.view_count += 1
        analytics.last_viewed_at = datetime.utcnow()
        db.commit()
    
    return PhotoResponse(
        id=photo.id,
        user_id=photo.user_id,
        filename=photo.filename,
        file_size=photo.file_size,
        mime_type=photo.mime_type,
        width=photo.width,
        height=photo.height,
        s3_key=photo.s3_key,
        s3_url=photo.s3_url,
        thumbnail_s3_key=photo.thumbnail_s3_key,
        thumbnail_s3_url=photo.thumbnail_s3_url,
        tags=photo.tags or [],
        created_at=photo.created_at
    )


@router.delete("/{photo_id}", response_model=PhotoDeleteResponse)
async def delete_photo(
    photo_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a photo.
    
    - **photo_id**: Photo UUID
    """
    photo = db.query(Photo).filter(
        Photo.id == photo_id,
        Photo.user_id == current_user.id
    ).first()
    
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo not found"
        )
    
    # Delete from S3
    s3_service = get_s3_service()
    s3_service.delete_photo(photo.s3_key)
    if photo.thumbnail_s3_key:
        s3_service.delete_photo(photo.thumbnail_s3_key)
    
    # Remove from vector store
    vector_store = get_vector_store()
    vector_store.remove(str(photo_id))
    
    # Delete from database (analytics will cascade)
    db.delete(photo)
    db.commit()
    
    return PhotoDeleteResponse(
        success=True,
        message="Photo deleted successfully"
    )


@router.get("/{photo_id}/analytics", response_model=PhotoAnalyticsResponse)
async def get_photo_analytics(
    photo_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get analytics for a photo.
    
    - **photo_id**: Photo UUID
    """
    # Verify photo ownership
    photo = db.query(Photo).filter(
        Photo.id == photo_id,
        Photo.user_id == current_user.id
    ).first()
    
    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo not found"
        )
    
    analytics = db.query(PhotoAnalytics).filter(PhotoAnalytics.photo_id == photo_id).first()
    
    if not analytics:
        # Create default analytics
        analytics = PhotoAnalytics(
            photo_id=photo_id,
            view_count=0,
            search_hit_count=0
        )
        db.add(analytics)
        db.commit()
        db.refresh(analytics)
    
    return PhotoAnalyticsResponse(
        photo_id=analytics.photo_id,
        view_count=analytics.view_count,
        search_hit_count=analytics.search_hit_count,
        last_viewed_at=analytics.last_viewed_at
    )
