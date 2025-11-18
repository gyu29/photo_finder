package com.zecrilox.photo_finder.di

import android.content.Context
import androidx.room.Room
import com.zecrilox.photo_finder.data.local.PhotoFinderDatabase
import com.zecrilox.photo_finder.data.local.dao.PhotoDao
import com.zecrilox.photo_finder.data.local.dao.SearchHistoryDao
import com.zecrilox.photo_finder.data.local.dao.UserSettingsDao
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {

    @Provides
    @Singleton
    fun providePhotoFinderDatabase(
        @ApplicationContext context: Context
    ): PhotoFinderDatabase {
        return Room.databaseBuilder(
            context,
            PhotoFinderDatabase::class.java,
            PhotoFinderDatabase.DATABASE_NAME
        )
            .fallbackToDestructiveMigration()
            .build()
    }

    @Provides
    @Singleton
    fun providePhotoDao(database: PhotoFinderDatabase): PhotoDao {
        return database.photoDao()
    }

    @Provides
    @Singleton
    fun provideSearchHistoryDao(database: PhotoFinderDatabase): SearchHistoryDao {
        return database.searchHistoryDao()
    }

    @Provides
    @Singleton
    fun provideUserSettingsDao(database: PhotoFinderDatabase): UserSettingsDao {
        return database.userSettingsDao()
    }
}
