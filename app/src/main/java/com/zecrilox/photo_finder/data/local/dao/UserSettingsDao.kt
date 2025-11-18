package com.zecrilox.photo_finder.data.local.dao

import androidx.room.*
import com.zecrilox.photo_finder.data.local.entity.UserSettingsEntity
import kotlinx.coroutines.flow.Flow

@Dao
interface UserSettingsDao {
    @Query("SELECT * FROM user_settings WHERE userId = :userId")
    fun getUserSettings(userId: String): Flow<UserSettingsEntity?>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertSettings(settings: UserSettingsEntity)

    @Update
    suspend fun updateSettings(settings: UserSettingsEntity)

    @Query("UPDATE user_settings SET language = :language WHERE userId = :userId")
    suspend fun updateLanguage(userId: String, language: String)

    @Query("UPDATE user_settings SET autoIndexEnabled = :enabled WHERE userId = :userId")
    suspend fun updateAutoIndexing(userId: String, enabled: Boolean)

    @Query("DELETE FROM user_settings WHERE userId = :userId")
    suspend fun deleteSettings(userId: String)
}
