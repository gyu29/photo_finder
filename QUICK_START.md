# Quick Start Guide - AI Photo Search App

## 🚀 Getting Started in 5 Minutes

### Prerequisites Check
- [ ] Android Studio Hedgehog or later installed
- [ ] JDK 11 or later installed
- [ ] Android SDK with API 26+ installed
- [ ] At least 4GB RAM available
- [ ] Internet connection for dependencies

---

## Step 1: Open Project in Android Studio

1. Open Android Studio
2. Click "Open" or "File > Open"
3. Navigate to: `c:\Users\choon\AndroidStudioProjects\photo_finder`
4. Click OK
5. Wait for Gradle sync to complete (2-5 minutes)

**If Gradle sync fails:**
- Go to File > Invalidate Caches / Restart
- Check that JDK is properly configured: File > Project Structure > SDK Location

---

## Step 2: Verify Project Structure

After Gradle sync, you should see:

```
photo_finder/
├── app/
│   ├── src/main/java/com/zecrilox/photo_finder/
│   │   ├── data/           ✅ Complete
│   │   ├── domain/         ✅ Complete
│   │   ├── presentation/   ✅ Partial (Home & Search done)
│   │   ├── di/             ✅ Complete
│   │   ├── util/           ✅ Complete
│   │   ├── PhotoFinderApplication.kt  ✅
│   │   └── MainActivity.kt            ✅
│   └── build.gradle        ✅ Updated with all dependencies
├── README.md               ✅
├── IMPLEMENTATION_GUIDE.md ✅
├── API_DOCUMENTATION.md    ✅
├── PROJECT_SUMMARY.md      ✅
└── QUICK_START.md          ← You are here
```

---

## Step 3: Build the Project

### Option A: Using Android Studio UI
1. Click hammer icon (🔨) or "Build > Make Project"
2. Wait for build to complete
3. Check "Build" tab at bottom for any errors

### Option B: Using Terminal
```bash
# Windows (PowerShell)
cd c:\Users\choon\AndroidStudioProjects\photo_finder
.\gradlew.bat assembleDebug

# macOS/Linux
cd ~/AndroidStudioProjects/photo_finder
./gradlew assembleDebug
```

**Expected Output**: `BUILD SUCCESSFUL`

---

## Step 4: Run on Emulator

### Create Emulator (if needed)
1. Tools > Device Manager
2. Click "Create Device"
3. Select "Pixel 5" or similar
4. Select System Image: API 33 (Android 13) or higher
5. Click Finish

### Run App
1. Select emulator from device dropdown
2. Click Run button (▶️) or press Shift+F10
3. Wait for app to launch (30-60 seconds first time)

**What you should see:**
- ✅ Home screen with "Photo Finder" title
- ✅ Search bar with Korean placeholder text
- ✅ Empty gallery message
- ✅ Settings button in top right

---

## Step 5: Test Navigation

### Test Search Screen
1. Tap the search bar
2. You should navigate to Search screen
3. See Korean placeholder: "사진 검색하기..."
4. See example searches in Korean
5. Tap back to return to Home

**Current Functionality:**
- ✅ Home screen display
- ✅ Search screen navigation
- ✅ Search input field
- ✅ Example suggestions
- ⏳ Actual search (backend needed)
- ⏳ Photo gallery (permission needed)
- ⏳ Photo indexing (implementation needed)

---

## What Works Right Now

### ✅ Working Features
1. App launches without crashes
2. Navigation between Home and Search screens
3. UI displays correctly
4. Material3 theming
5. Korean language support in UI
6. Database schema is ready (but empty)
7. API client is configured (but no backend yet)

### ⏳ Not Working Yet (Expected)
1. Photo gallery - needs permission implementation
2. Photo search - needs backend API
3. Photo indexing - needs worker implementation
4. Settings screen - not created yet
5. Photo detail - not created yet

---

## Next Development Steps

### Priority 1: Run Basic UI ✅
You can run the app and see the UI working!

### Priority 2: Add Backend (Choose One)

#### Option A: Use Mock Data (Quick Testing)
Create mock repository that returns fake photos:
```kotlin
// In HomeViewModel
val photos = flowOf(
    listOf(
        Photo(id = "1", ... fake data ...),
        Photo(id = "2", ... fake data ...)
    )
)
```

#### Option B: Set Up Real Backend
Follow `IMPLEMENTATION_GUIDE.md` Section 7:
1. Install Python 3.9+
2. Install FastAPI and dependencies
3. Run backend on localhost:8000
4. Test API with cURL or Postman

### Priority 3: Implement Photo Access
Follow `IMPLEMENTATION_GUIDE.md` Section 1:
1. Request storage permissions
2. Access MediaStore
3. Display photos in grid
4. Extract EXIF metadata

### Priority 4: Implement Search
Follow `IMPLEMENTATION_GUIDE.md` Section 3:
1. Create SearchViewModel
2. Implement SearchRepository
3. Connect to backend API
4. Display search results

---

## Troubleshooting

### Problem: Gradle Sync Failed
**Solution:**
1. File > Invalidate Caches / Restart
2. Check internet connection
3. Delete `.gradle` folder and sync again
4. Update Gradle: File > Project Structure > Project > Gradle Version

### Problem: Build Failed - "Cannot find symbol"
**Solution:**
1. Build > Clean Project
2. Build > Rebuild Project
3. Check all import statements

### Problem: App Crashes on Launch
**Solution:**
1. Check Logcat for error messages
2. Verify AndroidManifest.xml has proper application name
3. Check that Hilt is properly configured
4. Ensure all @HiltAndroidApp and @AndroidEntryPoint annotations are present

### Problem: "JAVA_HOME is not set"
**Solution:**
1. Install JDK 11 or later
2. Set JAVA_HOME environment variable
3. Or configure in Android Studio: File > Project Structure > SDK Location

### Problem: Emulator is Slow
**Solution:**
1. Tools > Device Manager > Create faster emulator
2. Enable Hardware Acceleration (HAXM on Windows, Hypervisor.framework on Mac)
3. Allocate more RAM to emulator (2GB minimum)
4. Or use a physical Android device

### Problem: No Photos Showing
**Expected:** Gallery feature is not implemented yet
**Fix:** Follow IMPLEMENTATION_GUIDE.md to add gallery access

### Problem: Search Doesn't Work
**Expected:** Backend API is not running
**Fix:** Either set up backend or use mock data for testing

---

## Testing Without Backend

You can test the UI without a backend by creating mock ViewModels:

```kotlin
// presentation/home/HomeViewModel.kt
@HiltViewModel
class HomeViewModel @Inject constructor() : ViewModel() {
    // Mock photos for testing
    val photos = MutableStateFlow(
        listOf(
            Photo(
                id = "1",
                userId = "test",
                originalUri = "https://picsum.photos/400",
                // ... other fields
            )
        )
    )
}
```

---

## Development Workflow

### Daily Development
1. Open Android Studio
2. Pull latest changes (if using Git)
3. Run app on emulator
4. Make changes to code
5. Press Ctrl+F9 to rebuild
6. App will automatically update (Hot Reload)

### Before Committing
1. Build > Clean Project
2. Build > Rebuild Project
3. Run > Run 'app'
4. Test main features
5. Check for no errors in Logcat

---

## Useful Android Studio Shortcuts

- **Run App**: Shift + F10
- **Debug App**: Shift + F9
- **Stop App**: Ctrl + F2
- **Build Project**: Ctrl + F9
- **Clean Project**: Build Menu
- **Find in Files**: Ctrl + Shift + F
- **Go to Class**: Ctrl + N
- **Recent Files**: Ctrl + E
- **Refactor/Rename**: Shift + F6

---

## Directory Structure Quick Reference

### Where to Find Things

**UI Screens**: `presentation/`
- Home: `presentation/home/HomeScreen.kt`
- Search: `presentation/search/SearchScreen.kt`

**Database**: `data/local/`
- Entities: `data/local/entity/`
- DAOs: `data/local/dao/`

**API**: `data/remote/`
- API Interface: `data/remote/api/PhotoFinderApi.kt`
- DTOs: `data/remote/dto/`

**Models**: `domain/model/`
- Photo.kt
- Search.kt
- User.kt

**DI Setup**: `di/`
- AppModule.kt
- DatabaseModule.kt
- NetworkModule.kt

---

## Resources & References

### Documentation
- [README.md](README.md) - Project overview
- [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md) - Detailed implementation steps
- [API_DOCUMENTATION.md](API_DOCUMENTATION.md) - Backend API specs
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Current status

### External Links
- [Jetpack Compose](https://developer.android.com/jetpack/compose)
- [Room Database](https://developer.android.com/training/data-storage/room)
- [Hilt DI](https://developer.android.com/training/dependency-injection/hilt-android)
- [Kotlin Coroutines](https://kotlinlang.org/docs/coroutines-overview.html)

---

## Getting Help

### In Order of Preference:
1. Check `IMPLEMENTATION_GUIDE.md` for implementation details
2. Check `API_DOCUMENTATION.md` for API specs
3. Search in Android Studio: Double-press Shift
4. Check official Android documentation
5. Search Stack Overflow
6. Check GitHub Issues (if using Git)

---

## Success! 🎉

If you can:
- ✅ Build the project without errors
- ✅ Run app on emulator
- ✅ See Home screen with search bar
- ✅ Navigate to Search screen and back

**You're ready to start implementing features!**

Next step: Pick a task from `IMPLEMENTATION_GUIDE.md` and start coding! 🚀

---

**Happy Coding!** 💻✨
