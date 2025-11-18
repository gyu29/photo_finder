# AI Photo Search App - Android

An AI-powered mobile application that allows users to search their photo gallery using natural language descriptions in Korean or English.

## 🎯 Overview

Users can type queries like "강아지랑 공원에서 놀던 사진" or "dog at the park" and the AI will find matching photos from their gallery.

## 📱 Features

### Implemented
- ✅ Project structure with clean architecture (data/domain/presentation layers)
- ✅ Room database for local storage (photos, search history, settings)
- ✅ Retrofit API client for backend communication
- ✅ Hilt dependency injection
- ✅ Jetpack Compose UI with Material3
- ✅ Navigation component setup
- ✅ Home screen with search bar
- ✅ Search screen with Korean/English support

### To Be Implemented
- ⏳ Photo gallery access and permissions
- ⏳ EXIF metadata extraction
- ⏳ Photo indexing with batch upload
- ⏳ Image compression and thumbnail generation
- ⏳ AI-powered search with embeddings
- ⏳ Search results with relevance scores
- ⏳ Photo detail view
- ⏳ Similar photo search
- ⏳ Background photo sync with WorkManager
- ⏳ Settings screen
- ⏳ Onboarding flow
- ⏳ Notification system for indexing progress

## 🏗️ Architecture

The app follows Clean Architecture principles with three main layers:

### Data Layer
- **Local**: Room database with DAOs for photos, search history, and settings
- **Remote**: Retrofit API clients for backend communication
- **Models**: DTOs for API requests/responses

### Domain Layer
- **Models**: Domain entities (Photo, Search, User)
- **Use Cases**: Business logic (to be implemented)

### Presentation Layer
- **UI**: Jetpack Compose screens
- **ViewModels**: State management (to be implemented)
- **Navigation**: Navigation component setup

## 🛠️ Tech Stack

### Core
- **Language**: Kotlin
- **Min SDK**: 26 (Android 8.0)
- **Target SDK**: 36

### Libraries
- **UI**: Jetpack Compose with Material3
- **Navigation**: Navigation Compose
- **DI**: Hilt
- **Database**: Room
- **Networking**: Retrofit2 + OkHttp
- **Image Loading**: Coil
- **Async**: Kotlin Coroutines + Flow
- **Serialization**: Gson + Kotlinx Serialization
- **Background Work**: WorkManager
- **Permissions**: Accompanist Permissions
- **Image Processing**: Compressor
- **EXIF**: AndroidX ExifInterface

## 📦 Project Structure

```
app/
├── src/main/java/com/zecrilox/photo_finder/
│   ├── data/
│   │   ├── local/
│   │   │   ├── dao/           # Room DAOs
│   │   │   ├── entity/        # Database entities
│   │   │   ├── converter/     # Type converters
│   │   │   └── PhotoFinderDatabase.kt
│   │   └── remote/
│   │       ├── api/           # Retrofit API interfaces
│   │       └── dto/           # Data transfer objects
│   ├── domain/
│   │   └── model/             # Domain models
│   ├── di/                     # Hilt modules
│   ├── presentation/
│   │   ├── home/              # Home screen
│   │   ├── search/            # Search screen
│   │   └── navigation/        # Navigation setup
│   ├── util/                   # Utilities and constants
│   ├── PhotoFinderApplication.kt
│   └── MainActivity.kt
```

## 🚀 Getting Started

### Prerequisites
1. Android Studio Hedgehog or later
2. JDK 11
3. Android SDK 26+

### Building the App

1. Clone the repository
2. Open in Android Studio
3. Sync Gradle files
4. Run on emulator or device

### Backend Setup

The app expects a backend API at `http://10.0.2.2:8000/` (for emulator). Update `Constants.BASE_URL` for physical devices.

Required backend endpoints:
- POST /api/auth/register
- POST /api/auth/login
- POST /api/photos/upload
- POST /api/photos/batch
- POST /api/search
- GET /api/search/history

## 🗄️ Database Schema

### Photos Table
- id, userId, originalUri, thumbnailUri
- fileSize, width, height, format
- timestamp, location (lat/lng), cameraInfo
- tags, embeddingId, indexingStatus

### Search History Table
- id, userId, query, resultCount
- selectedPhotoId, searchDurationMs, createdAt

### User Settings Table
- userId, language, processingMode
- autoIndexEnabled, indexOnWifiOnly
- notificationsEnabled, darkModeEnabled

## 📝 API Integration

### Photo Upload
```kotlin
POST /api/photos/upload
Body: {
  "user_id": "...",
  "photo_id": "...",
  "image_base64": "...",
  "metadata": { ... }
}
```

### Search
```kotlin
POST /api/search
Body: {
  "user_id": "...",
  "query": "강아지랑 공원에서",
  "limit": 20
}
```

## 🎨 UI Screens

### Home Screen
- Photo gallery grid (3 columns)
- Search bar at top
- Floating action button for indexing
- Status badge showing indexing progress

### Search Screen
- Large search input field
- Support for Korean and English
- Recent search history
- Example search suggestions
- Real-time search results

### Search Results (To Be Implemented)
- Grid display of matching photos
- Relevance scores and confidence percentages
- Sort by relevance/date/location
- Full-screen photo viewer

### Settings (To Be Implemented)
- Indexing controls
- Language selection
- Privacy settings
- Storage usage display

## 🔐 Permissions

The app requires the following permissions:
- `READ_MEDIA_IMAGES` (Android 13+)
- `READ_EXTERNAL_STORAGE` (Android 12 and below)
- `INTERNET` - For API communication
- `ACCESS_NETWORK_STATE` - Check network connectivity
- `POST_NOTIFICATIONS` - Show indexing progress
- `FOREGROUND_SERVICE` - Background indexing
- `WAKE_LOCK` - Keep device awake during indexing

## 🔧 Configuration

### Constants (util/Constants.kt)
- `BASE_URL`: Backend API URL
- `BATCH_SIZE`: Photos per batch (default: 50)
- `MAX_IMAGE_SIZE_BYTES`: Max upload size (10MB)
- `DEFAULT_SEARCH_LIMIT`: Results per search (20)
- `SEARCH_DEBOUNCE_MS`: Search delay (500ms)

## 🧪 Testing

(To be implemented)
- Unit tests for ViewModels and UseCases
- Integration tests for Repository layer
- UI tests with Compose testing framework

## 📱 Supported Android Versions

- **Minimum**: Android 8.0 (API 26)
- **Target**: Android 14+ (API 36)

## 🌐 Localization

Currently supports:
- Korean (한국어)
- English

## 🎯 Next Steps

1. Implement photo gallery access and permissions handling
2. Create photo indexing WorkManager jobs
3. Implement image compression and upload
4. Create ViewModels for state management
5. Build search results screen
6. Implement photo detail view
7. Add settings screen
8. Create onboarding flow
9. Implement background sync
10. Add notification system

## 📄 License

(Add your license here)

## 👥 Contributors

(Add contributors)

## 🤝 Contributing

(Add contribution guidelines)

---

Built with ❤️ using Jetpack Compose and Kotlin
