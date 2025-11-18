package com.zecrilox.photo_finder.data.local

import androidx.room.Database
import androidx.room.RoomDatabase
import androidx.room.TypeConverters
import com.zecrilox.photo_finder.data.local.converter.DateConverter
import com.zecrilox.photo_finder.data.local.converter.ListConverter
import com.zecrilox.photo_finder.data.local.dao.PhotoDao
import com.zecrilox.photo_finder.data.local.dao.SearchHistoryDao
import com.zecrilox.photo_finder.data.local.dao.UserSettingsDao
import com.zecrilox.photo_finder.data.local.entity.PhotoEntity
import com.zecrilox.photo_finder.data.local.entity.SearchHistoryEntity
import com.zecrilox.photo_finder.data.local.entity.UserSettingsEntity

@Database(
    entities = [
        PhotoEntity::class,
        SearchHistoryEntity::class,
        UserSettingsEntity::class
    ],
    version = 1,
    exportSchema = false
)
@TypeConverters(DateConverter::class, ListConverter::class)
abstract class PhotoFinderDatabase : RoomDatabase() {
    abstract fun photoDao(): PhotoDao
    abstract fun searchHistoryDao(): SearchHistoryDao
    abstract fun userSettingsDao(): UserSettingsDao

    companion object {
        const val DATABASE_NAME = "photo_finder_db"
    }
}
