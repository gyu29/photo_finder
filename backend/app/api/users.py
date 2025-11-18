from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from app.database import get_db
from app.models import User, Photo, SearchHistory, UserSettings
from app.schemas import (
    UserResponse,
    UserUpdate,
    UserStats,
    UserSettingsResponse,
    UserSettingsUpdate,
    MessageResponse
)
from app.core.security import get_current_user, get_password_hash, verify_password, validate_password_strength

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """
    Get current user information.
    """
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        subscription_tier=current_user.subscription_tier,
        created_at=current_user.created_at
    )


@router.put("/me", response_model=UserResponse)
async def update_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update user information.
    
    - **email**: New email address (optional)
    - **current_password**: Current password (required if changing password)
    - **new_password**: New password (optional)
    """
    # Update email if provided
    if user_update.email:
        # Check if email is already taken
        existing_user = db.query(User).filter(
            User.email == user_update.email,
            User.id != current_user.id
        ).first()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        current_user.email = user_update.email
    
    # Update password if provided
    if user_update.new_password:
        if not user_update.current_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password required to change password"
            )
        
        # Verify current password
        if not verify_password(user_update.current_password, current_user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Incorrect current password"
            )
        
        # Validate new password strength
        is_valid, message = validate_password_strength(user_update.new_password)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message
            )
        
        # Update password
        current_user.hashed_password = get_password_hash(user_update.new_password)
    
    current_user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(current_user)
    
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        subscription_tier=current_user.subscription_tier,
        created_at=current_user.created_at
    )


@router.delete("/me", response_model=MessageResponse)
async def delete_user(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete user account and all associated data.
    
    WARNING: This action cannot be undone!
    """
    # Get all user photos for S3 cleanup
    photos = db.query(Photo).filter(Photo.user_id == current_user.id).all()
    s3_keys = [photo.s3_key for photo in photos]
    
    # Delete from S3 (this will be done in background or async)
    from app.services.s3_service import get_s3_service
    s3_service = get_s3_service()
    if s3_keys:
        s3_service.delete_photos_batch(s3_keys)
    
    # Delete user (cascade will handle related records)
    db.delete(current_user)
    db.commit()
    
    return MessageResponse(
        message="Account deleted successfully"
    )


@router.get("/me/stats", response_model=UserStats)
async def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user statistics.
    """
    # Total photos
    total_photos = db.query(func.count(Photo.id)).filter(
        Photo.user_id == current_user.id
    ).scalar() or 0
    
    # Total searches
    total_searches = db.query(func.count(SearchHistory.id)).filter(
        SearchHistory.user_id == current_user.id
    ).scalar() or 0
    
    # Storage used (in MB)
    total_size = db.query(func.sum(Photo.file_size)).filter(
        Photo.user_id == current_user.id
    ).scalar() or 0
    storage_used_mb = total_size / (1024 * 1024)
    
    # Photos this month
    first_day_of_month = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    photos_this_month = db.query(func.count(Photo.id)).filter(
        Photo.user_id == current_user.id,
        Photo.created_at >= first_day_of_month
    ).scalar() or 0
    
    # Searches this month
    searches_this_month = db.query(func.count(SearchHistory.id)).filter(
        SearchHistory.user_id == current_user.id,
        SearchHistory.created_at >= first_day_of_month
    ).scalar() or 0
    
    return UserStats(
        total_photos=total_photos,
        total_searches=total_searches,
        storage_used_mb=round(storage_used_mb, 2),
        photos_this_month=photos_this_month,
        searches_this_month=searches_this_month
    )


@router.get("/me/settings", response_model=UserSettingsResponse)
async def get_user_settings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user settings.
    """
    settings = db.query(UserSettings).filter(
        UserSettings.user_id == current_user.id
    ).first()
    
    if not settings:
        # Create default settings
        settings = UserSettings(
            user_id=current_user.id,
            theme="system",
            language="ko",
            notifications_enabled=True,
            auto_tag=True,
            quality_preference="high"
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)
    
    return UserSettingsResponse(
        id=settings.id,
        user_id=settings.user_id,
        theme=settings.theme,
        language=settings.language,
        notifications_enabled=settings.notifications_enabled,
        auto_tag=settings.auto_tag,
        quality_preference=settings.quality_preference,
        updated_at=settings.updated_at
    )


@router.put("/me/settings", response_model=UserSettingsResponse)
async def update_user_settings(
    settings_update: UserSettingsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update user settings.
    
    - **theme**: UI theme (light, dark, system)
    - **language**: App language (ko, en)
    - **notifications_enabled**: Enable notifications
    - **auto_tag**: Automatically generate tags for photos
    - **quality_preference**: Photo quality (low, medium, high)
    """
    settings = db.query(UserSettings).filter(
        UserSettings.user_id == current_user.id
    ).first()
    
    if not settings:
        # Create settings if not exists
        settings = UserSettings(
            user_id=current_user.id,
            theme="system",
            language="ko",
            notifications_enabled=True,
            auto_tag=True,
            quality_preference="high"
        )
        db.add(settings)
    
    # Update fields
    if settings_update.theme is not None:
        settings.theme = settings_update.theme
    if settings_update.language is not None:
        settings.language = settings_update.language
    if settings_update.notifications_enabled is not None:
        settings.notifications_enabled = settings_update.notifications_enabled
    if settings_update.auto_tag is not None:
        settings.auto_tag = settings_update.auto_tag
    if settings_update.quality_preference is not None:
        settings.quality_preference = settings_update.quality_preference
    
    settings.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(settings)
    
    return UserSettingsResponse(
        id=settings.id,
        user_id=settings.user_id,
        theme=settings.theme,
        language=settings.language,
        notifications_enabled=settings.notifications_enabled,
        auto_tag=settings.auto_tag,
        quality_preference=settings.quality_preference,
        updated_at=settings.updated_at
    )
