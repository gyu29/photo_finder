from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
import time
from datetime import datetime

from app.database import get_db
from app.models import User, Photo, SearchHistory, PhotoAnalytics
from app.schemas import (
    SearchRequest,
    SimilarSearchRequest,
    SearchResponse,
    PhotoWithSimilarity,
    SearchHistoryList,
    SearchHistoryItem
)
from app.core.security import get_current_user
from app.services.ai_service import get_ai_service
from app.services.vector_store import get_vector_store

router = APIRouter(prefix="/search", tags=["Search"])


@router.post("", response_model=SearchResponse)
async def search_photos(
    request: SearchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Search photos using natural language query.
    
    - **query**: Search query (e.g., "sunset on the beach", "my dog")
    - **limit**: Maximum number of results (default 20, max 100)
    - **similarity_threshold**: Minimum similarity score (0.0-1.0, default 0.3)
    """
    start_time = time.time()
    
    # Get user's photo IDs
    user_photos = db.query(Photo.id).filter(Photo.user_id == current_user.id).all()
    user_photo_ids = [str(photo.id) for photo in user_photos]
    
    if not user_photo_ids:
        # Save search history
        search_history = SearchHistory(
            user_id=current_user.id,
            query=request.query,
            results_count=0
        )
        db.add(search_history)
        db.commit()
        
        return SearchResponse(
            results=[],
            query=request.query,
            total_results=0,
            search_time_ms=(time.time() - start_time) * 1000
        )
    
    # Generate query embedding
    ai_service = get_ai_service()
    query_embedding = ai_service.get_text_embedding(request.query)
    
    # Search in vector store
    vector_store = get_vector_store()
    similar_photos = vector_store.search(
        query_embedding=query_embedding,
        k=request.limit,
        user_photo_ids=user_photo_ids
    )
    
    # Filter by similarity threshold
    filtered_results = [
        result for result in similar_photos
        if result['similarity'] >= request.similarity_threshold
    ]
    
    # Get photo details
    photo_ids = [UUID(result['photo_id']) for result in filtered_results]
    photos = db.query(Photo).filter(Photo.id.in_(photo_ids)).all()
    
    # Create photo lookup
    photo_lookup = {str(photo.id): photo for photo in photos}
    
    # Build response
    results = []
    for result in filtered_results:
        photo_id = result['photo_id']
        if photo_id in photo_lookup:
            photo = photo_lookup[photo_id]
            results.append(
                PhotoWithSimilarity(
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
                    created_at=photo.created_at,
                    similarity=result['similarity']
                )
            )
            
            # Update analytics
            analytics = db.query(PhotoAnalytics).filter(
                PhotoAnalytics.photo_id == photo.id
            ).first()
            if analytics:
                analytics.search_hit_count += 1
    
    db.commit()
    
    # Save search history
    search_history = SearchHistory(
        user_id=current_user.id,
        query=request.query,
        results_count=len(results)
    )
    db.add(search_history)
    db.commit()
    
    search_time = (time.time() - start_time) * 1000
    
    return SearchResponse(
        results=results,
        query=request.query,
        total_results=len(results),
        search_time_ms=search_time
    )


@router.post("/similar", response_model=SearchResponse)
async def search_similar_photos(
    request: SimilarSearchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Find photos similar to a given photo.
    
    - **photo_id**: Reference photo UUID
    - **limit**: Maximum number of results (default 20, max 100)
    - **similarity_threshold**: Minimum similarity score (0.0-1.0, default 0.5)
    """
    start_time = time.time()
    
    # Get reference photo
    reference_photo = db.query(Photo).filter(
        Photo.id == request.photo_id,
        Photo.user_id == current_user.id
    ).first()
    
    if not reference_photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo not found"
        )
    
    if not reference_photo.embedding:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Photo has no embedding"
        )
    
    # Get user's photo IDs (exclude reference photo)
    user_photos = db.query(Photo.id).filter(
        Photo.user_id == current_user.id,
        Photo.id != request.photo_id
    ).all()
    user_photo_ids = [str(photo.id) for photo in user_photos]
    
    if not user_photo_ids:
        return SearchResponse(
            results=[],
            query=f"Similar to {reference_photo.filename}",
            total_results=0,
            search_time_ms=(time.time() - start_time) * 1000
        )
    
    # Search in vector store
    vector_store = get_vector_store()
    similar_photos = vector_store.search(
        query_embedding=reference_photo.embedding,
        k=request.limit,
        user_photo_ids=user_photo_ids
    )
    
    # Filter by similarity threshold
    filtered_results = [
        result for result in similar_photos
        if result['similarity'] >= request.similarity_threshold
    ]
    
    # Get photo details
    photo_ids = [UUID(result['photo_id']) for result in filtered_results]
    photos = db.query(Photo).filter(Photo.id.in_(photo_ids)).all()
    
    # Create photo lookup
    photo_lookup = {str(photo.id): photo for photo in photos}
    
    # Build response
    results = []
    for result in filtered_results:
        photo_id = result['photo_id']
        if photo_id in photo_lookup:
            photo = photo_lookup[photo_id]
            results.append(
                PhotoWithSimilarity(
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
                    created_at=photo.created_at,
                    similarity=result['similarity']
                )
            )
    
    search_time = (time.time() - start_time) * 1000
    
    return SearchResponse(
        results=results,
        query=f"Similar to {reference_photo.filename}",
        total_results=len(results),
        search_time_ms=search_time
    )


@router.get("/history", response_model=SearchHistoryList)
async def get_search_history(
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's search history.
    
    - **limit**: Maximum number of history items (default 50, max 100)
    """
    history = db.query(SearchHistory).filter(
        SearchHistory.user_id == current_user.id
    ).order_by(SearchHistory.created_at.desc()).limit(limit).all()
    
    items = [
        SearchHistoryItem(
            id=item.id,
            query=item.query,
            results_count=item.results_count,
            created_at=item.created_at
        )
        for item in history
    ]
    
    total = db.query(SearchHistory).filter(
        SearchHistory.user_id == current_user.id
    ).count()
    
    return SearchHistoryList(
        searches=items,
        total=total
    )


@router.delete("/history", response_model=dict)
async def clear_search_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Clear user's search history.
    """
    deleted_count = db.query(SearchHistory).filter(
        SearchHistory.user_id == current_user.id
    ).delete()
    
    db.commit()
    
    return {
        "message": f"Cleared {deleted_count} search history items"
    }
