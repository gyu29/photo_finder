# AI Photo Search App - Implementation Guide

This guide provides detailed instructions for implementing the remaining features of the AI Photo Search App.

## 📋 Table of Contents

1. [Photo Gallery Access & Permissions](#1-photo-gallery-access--permissions)
2. [Photo Indexing System](#2-photo-indexing-system)
3. [Search Functionality](#3-search-functionality)
4. [ViewModels & State Management](#4-viewmodels--state-management)
5. [Background Sync](#5-background-sync)
6. [Remaining UI Screens](#6-remaining-ui-screens)
7. [Backend API Setup](#7-backend-api-setup)
8. [AI Service Setup](#8-ai-service-setup)

---

## 1. Photo Gallery Access & Permissions

### 1.1 Create Permission Handler

**File**: `presentation/permissions/PermissionHandler.kt`

```kotlin
@Composable
fun RequestStoragePermission(
    onPermissionGranted: () -> Unit,
    onPermissionDenied: () -> Unit
) {
    val permissionsState = rememberMultiplePermissionsState(
        permissions = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            listOf(Manifest.permission.READ_MEDIA_IMAGES)
        } else {
            listOf(Manifest.permission.READ_EXTERNAL_STORAGE)
        }
    )
    
    LaunchedEffect(permissionsState.allPermissionsGranted) {
        if (permissionsState.allPermissionsGranted) {
            onPermissionGranted()
        }
    }
}
```

### 1.2 Create Gallery Manager

**File**: `data/local/GalleryManager.kt`

```kotlin
@Singleton
class GalleryManager @Inject constructor(
    @ApplicationContext private val context: Context
) {
    suspend fun getAllPhotos(): List<GalleryPhoto> = withContext(Dispatchers.IO) {
        val photos = mutableListOf<GalleryPhoto>()
        val uri = MediaStore.Images.Media.EXTERNAL_CONTENT_URI
        val projection = arrayOf(
            MediaStore.Images.Media._ID,
            MediaStore.Images.Media.DISPLAY_NAME,
            MediaStore.Images.Media.DATE_TAKEN,
            MediaStore.Images.Media.SIZE,
            MediaStore.Images.Media.WIDTH,
            MediaStore.Images.Media.HEIGHT
        )
        
        context.contentResolver.query(
            uri,
            projection,
            null,
            null,
            "${MediaStore.Images.Media.DATE_TAKEN} DESC"
        )?.use { cursor ->
            // Parse cursor and extract photo data
            // Extract EXIF metadata using ExifInterface
        }
        
        photos
    }
}
```

### 1.3 Extract EXIF Metadata

```kotlin
fun extractExifData(uri: Uri): ExifData {
    val inputStream = context.contentResolver.openInputStream(uri)
    val exif = ExifInterface(inputStream!!)
    
    return ExifData(
        latitude = exif.latLong?.get(0),
        longitude = exif.latLong?.get(1),
        dateTaken = exif.getAttribute(ExifInterface.TAG_DATETIME),
        cameraMake = exif.getAttribute(ExifInterface.TAG_MAKE),
        cameraModel = exif.getAttribute(ExifInterface.TAG_MODEL)
    )
}
```

---

## 2. Photo Indexing System

### 2.1 Create Photo Repository

**File**: `data/repository/PhotoRepository.kt`

```kotlin
@Singleton
class PhotoRepository @Inject constructor(
    private val photoDao: PhotoDao,
    private val api: PhotoFinderApi,
    private val galleryManager: GalleryManager,
    private val prefs: SharedPreferences
) {
    suspend fun syncPhotos(): Result<Unit> {
        // Get all photos from gallery
        val galleryPhotos = galleryManager.getAllPhotos()
        
        // Get already indexed photos from DB
        val indexedPhotos = photoDao.getAllPhotos(getCurrentUserId()).first()
        
        // Find new photos
        val newPhotos = galleryPhotos.filter { galleryPhoto ->
            indexedPhotos.none { it.originalUri == galleryPhoto.uri }
        }
        
        // Save to local DB with PENDING status
        photoDao.insertPhotos(newPhotos.map { it.toEntity() })
        
        return Result.Success(Unit)
    }
}
```

### 2.2 Create Image Compressor

```kotlin
suspend fun compressImage(uri: Uri): File = withContext(Dispatchers.IO) {
    Compressor.compress(context, File(uri.path!!)) {
        resolution(1024, 1024)
        quality(80)
        format(Bitmap.CompressFormat.JPEG)
    }
}
```

### 2.3 Create Batch Upload Worker

**File**: `worker/PhotoIndexingWorker.kt`

```kotlin
@HiltWorker
class PhotoIndexingWorker @AssistedInject constructor(
    @Assisted context: Context,
    @Assisted params: WorkerParameters,
    private val repository: PhotoRepository
) : CoroutineWorker(context, params) {
    
    override suspend fun doWork(): Result {
        setForeground(createForegroundInfo())
        
        val pendingPhotos = repository.getPendingPhotos(BATCH_SIZE)
        
        pendingPhotos.chunked(BATCH_SIZE).forEach { batch ->
            try {
                // Compress images
                val compressed = batch.map { compressImage(it.uri) }
                
                // Convert to base64
                val base64Images = compressed.map { encodeToBase64(it) }
                
                // Upload batch
                repository.uploadBatch(base64Images)
                
                // Update status
                batch.forEach { photo ->
                    repository.updateStatus(photo.id, IndexingStatus.INDEXED)
                }
                
                // Update progress
                setProgress(workDataOf("progress" to processed))
                
            } catch (e: Exception) {
                // Mark as failed
                batch.forEach { photo ->
                    repository.updateStatus(photo.id, IndexingStatus.FAILED)
                }
            }
        }
        
        return Result.success()
    }
    
    private fun createForegroundInfo(): ForegroundInfo {
        val notification = NotificationCompat.Builder(context, CHANNEL_ID)
            .setContentTitle("사진 인덱싱 중")
            .setProgress(100, 0, false)
            .setSmallIcon(R.drawable.ic_notification)
            .build()
        
        return ForegroundInfo(NOTIFICATION_ID, notification)
    }
}
```

---

## 3. Search Functionality

### 3.1 Create Search Repository

**File**: `data/repository/SearchRepository.kt`

```kotlin
@Singleton
class SearchRepository @Inject constructor(
    private val api: PhotoFinderApi,
    private val searchHistoryDao: SearchHistoryDao,
    private val photoDao: PhotoDao,
    private val prefs: SharedPreferences
) {
    suspend fun search(query: String): Result<PhotoSearchResult> {
        val startTime = System.currentTimeMillis()
        
        return try {
            val response = api.search(
                token = "Bearer ${getToken()}",
                request = SearchRequest(
                    userId = getCurrentUserId(),
                    query = query
                )
            )
            
            if (response.isSuccessful && response.body()?.success == true) {
                val data = response.body()!!.data!!
                
                // Get full photo details from local DB
                val photos = data.results.map { result ->
                    photoDao.getPhotoById(result.photoId)?.toDomain()
                }
                
                // Save to search history
                val duration = System.currentTimeMillis() - startTime
                searchHistoryDao.insertSearch(
                    SearchHistoryEntity(
                        id = UUID.randomUUID().toString(),
                        userId = getCurrentUserId(),
                        query = query,
                        resultCount = data.resultCount,
                        searchDurationMs = duration,
                        createdAt = Date()
                    )
                )
                
                Result.Success(/* map to domain model */)
            } else {
                Result.Error(Exception("Search failed"))
            }
        } catch (e: Exception) {
            Result.Error(e)
        }
    }
}
```

---

## 4. ViewModels & State Management

### 4.1 Create HomeViewModel

**File**: `presentation/home/HomeViewModel.kt`

```kotlin
@HiltViewModel
class HomeViewModel @Inject constructor(
    private val photoRepository: PhotoRepository,
    private val searchRepository: SearchRepository
) : ViewModel() {
    
    private val _uiState = MutableStateFlow(HomeUiState())
    val uiState: StateFlow<HomeUiState> = _uiState.asStateFlow()
    
    val photos = photoRepository.getAllPhotos()
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5000),
            initialValue = emptyList()
        )
    
    fun startIndexing() {
        viewModelScope.launch {
            _uiState.update { it.copy(isIndexing = true) }
            photoRepository.startIndexing()
        }
    }
}

data class HomeUiState(
    val isIndexing: Boolean = false,
    val indexedCount: Int = 0,
    val totalCount: Int = 0,
    val error: String? = null
)
```

### 4.2 Create SearchViewModel

**File**: `presentation/search/SearchViewModel.kt`

```kotlin
@HiltViewModel
class SearchViewModel @Inject constructor(
    private val searchRepository: SearchRepository
) : ViewModel() {
    
    private val _searchQuery = MutableStateFlow("")
    val searchQuery: StateFlow<String> = _searchQuery.asStateFlow()
    
    private val _searchResults = MutableStateFlow<SearchUiState>(SearchUiState.Idle)
    val searchResults: StateFlow<SearchUiState> = _searchResults.asStateFlow()
    
    init {
        viewModelScope.launch {
            searchQuery
                .debounce(500)
                .filter { it.length >= 2 }
                .collectLatest { query ->
                    performSearch(query)
                }
        }
    }
    
    private suspend fun performSearch(query: String) {
        _searchResults.value = SearchUiState.Loading
        
        when (val result = searchRepository.search(query)) {
            is Result.Success -> {
                _searchResults.value = SearchUiState.Success(result.data)
            }
            is Result.Error -> {
                _searchResults.value = SearchUiState.Error(result.exception.message)
            }
        }
    }
}
```

---

## 5. Background Sync

### 5.1 Create Photo Sync Worker

**File**: `worker/PhotoSyncWorker.kt`

```kotlin
@HiltWorker
class PhotoSyncWorker @AssistedInject constructor(
    @Assisted context: Context,
    @Assisted params: WorkerParameters,
    private val repository: PhotoRepository
) : CoroutineWorker(context, params) {
    
    override suspend fun doWork(): Result {
        // Check if new photos exist
        repository.syncPhotos()
        
        // If auto-index enabled, start indexing
        if (shouldAutoIndex()) {
            enqueueIndexingWork()
        }
        
        return Result.success()
    }
}
```

### 5.2 Schedule Periodic Sync

```kotlin
fun schedulePeriodicSync(context: Context) {
    val constraints = Constraints.Builder()
        .setRequiredNetworkType(NetworkType.CONNECTED)
        .setRequiresBatteryNotLow(true)
        .build()
    
    val syncRequest = PeriodicWorkRequestBuilder<PhotoSyncWorker>(
        repeatInterval = 6,
        repeatIntervalTimeUnit = TimeUnit.HOURS
    )
        .setConstraints(constraints)
        .build()
    
    WorkManager.getInstance(context)
        .enqueueUniquePeriodicWork(
            "photo_sync",
            ExistingPeriodicWorkPolicy.KEEP,
            syncRequest
        )
}
```

---

## 6. Remaining UI Screens

### 6.1 Search Results Screen

Create: `presentation/results/SearchResultsScreen.kt`
- Grid layout with lazy loading
- Display relevance scores
- Handle empty states
- Implement pull-to-refresh

### 6.2 Photo Detail Screen

Create: `presentation/detail/PhotoDetailScreen.kt`
- Full-screen image viewer
- Pinch-to-zoom
- Display metadata
- "Find similar" button
- Share functionality

### 6.3 Settings Screen

Create: `presentation/settings/SettingsScreen.kt`
- Language selection
- Indexing preferences
- Privacy controls
- Storage usage
- About section

### 6.4 Onboarding Screen

Create: `presentation/onboarding/OnboardingScreen.kt`
- Welcome message
- Permission requests
- Feature highlights
- Start indexing button

---

## 7. Backend API Setup

### Requirements

- Python 3.9+ with FastAPI
- PostgreSQL database
- FAISS or Pinecone for vector database

### Quick Start

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install fastapi uvicorn sqlalchemy psycopg2-binary transformers torch pillow

# Run server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Key Endpoints to Implement

1. **POST /api/auth/register** - User registration
2. **POST /api/auth/login** - User login
3. **POST /api/photos/upload** - Single photo upload
4. **POST /api/photos/batch** - Batch photo upload
5. **POST /api/search** - Text-to-image search
6. **GET /api/search/history** - Search history

---

## 8. AI Service Setup

### Using CLIP Model

```python
from transformers import CLIPProcessor, CLIPModel
import torch

# Load model
model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

# Image embedding
def get_image_embedding(image):
    inputs = processor(images=image, return_tensors="pt")
    with torch.no_grad():
        image_features = model.get_image_features(**inputs)
    return image_features.numpy()

# Text embedding
def get_text_embedding(text):
    inputs = processor(text=text, return_tensors="pt", padding=True)
    with torch.no_grad():
        text_features = model.get_text_features(**inputs)
    return text_features.numpy()
```

### Vector Search with FAISS

```python
import faiss
import numpy as np

# Create index
dimension = 512
index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity

# Add vectors
index.add(embeddings)

# Search
k = 20  # number of results
D, I = index.search(query_embedding, k)
```

---

## 🎯 Implementation Priority

1. ✅ Project setup (completed)
2. 🔄 Photo gallery access and permissions (next)
3. 🔄 Photo indexing with compression
4. 🔄 Search functionality
5. 🔄 ViewModels and state management
6. 🔄 Search results screen
7. 🔄 Background sync
8. 🔄 Settings screen
9. 🔄 Photo detail view
10. 🔄 Onboarding flow

---

## 📚 Additional Resources

- [Jetpack Compose Documentation](https://developer.android.com/jetpack/compose)
- [Room Database Guide](https://developer.android.com/training/data-storage/room)
- [WorkManager Guide](https://developer.android.com/topic/libraries/architecture/workmanager)
- [CLIP Model Documentation](https://huggingface.co/openai/clip-vit-base-patch32)
- [FAISS Documentation](https://github.com/facebookresearch/faiss)

---

## 🐛 Common Issues & Solutions

### Issue: Permission not granted
**Solution**: Check AndroidManifest.xml and implement runtime permission requests

### Issue: Out of memory during batch upload
**Solution**: Reduce batch size in Constants.kt

### Issue: Slow image compression
**Solution**: Use lower quality setting or reduce max dimensions

### Issue: Backend connection failed
**Solution**: For emulator use 10.0.2.2, for physical device use computer's IP

---

## 💡 Tips

1. Test on real device for better performance
2. Use Android Studio Profiler to monitor memory
3. Implement proper error handling for network requests
4. Cache images aggressively to improve UX
5. Use Timber for logging in development
6. Implement analytics to track user behavior
7. Add ProGuard rules for release builds
8. Write unit tests for ViewModels and repositories

---

Good luck with the implementation! 🚀
