package com.zecrilox.photo_finder.util

object Constants {
    // API Configuration
    const val BASE_URL = "http://10.0.2.2:8000/" // For Android Emulator, use 10.0.2.2 for localhost
    const val API_TIMEOUT_SECONDS = 30L
    
    // Indexing Configuration
    const val BATCH_SIZE = 50
    const val MAX_IMAGE_SIZE_BYTES = 10 * 1024 * 1024 // 10MB
    const val MAX_DIMENSION = 1024
    const val THUMBNAIL_SIZE = 256
    
    // Search Configuration
    const val DEFAULT_SEARCH_LIMIT = 20
    const val MAX_SEARCH_HISTORY = 50
    const val SEARCH_DEBOUNCE_MS = 500L
    const val MIN_QUERY_LENGTH = 2
    
    // Cache Configuration
    const val CACHE_EXPIRY_HOURS = 24
    const val MAX_CACHE_SIZE_MB = 100
    
    // Permissions
    const val PERMISSION_READ_EXTERNAL_STORAGE = android.Manifest.permission.READ_EXTERNAL_STORAGE
    const val PERMISSION_READ_MEDIA_IMAGES = android.Manifest.permission.READ_MEDIA_IMAGES // Android 13+
    
    // SharedPreferences
    const val PREFS_NAME = "photo_finder_prefs"
    const val KEY_USER_ID = "user_id"
    const val KEY_USER_TOKEN = "user_token"
    const val KEY_REFRESH_TOKEN = "refresh_token"
    const val KEY_IS_ONBOARDING_COMPLETED = "is_onboarding_completed"
    
    // WorkManager
    const val WORK_TAG_PHOTO_INDEXING = "photo_indexing"
    const val WORK_TAG_PHOTO_SYNC = "photo_sync"
    const val WORK_NAME_PERIODIC_SYNC = "periodic_photo_sync"
    
    // Notification Channels
    const val NOTIFICATION_CHANNEL_ID_INDEXING = "indexing_channel"
    const val NOTIFICATION_CHANNEL_NAME_INDEXING = "Photo Indexing"
    const val NOTIFICATION_ID_INDEXING = 1001
}
