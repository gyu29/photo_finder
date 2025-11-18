package com.zecrilox.photo_finder.data.local.dao

import androidx.room.*
import com.zecrilox.photo_finder.data.local.entity.SearchHistoryEntity
import kotlinx.coroutines.flow.Flow

@Dao
interface SearchHistoryDao {
    @Query("SELECT * FROM search_history WHERE userId = :userId ORDER BY createdAt DESC LIMIT :limit")
    fun getRecentSearches(userId: String, limit: Int = 50): Flow<List<SearchHistoryEntity>>

    @Query("SELECT * FROM search_history WHERE userId = :userId AND query LIKE '%' || :searchQuery || '%' ORDER BY createdAt DESC LIMIT :limit")
    suspend fun searchHistory(userId: String, searchQuery: String, limit: Int = 10): List<SearchHistoryEntity>

    @Query("SELECT DISTINCT query FROM search_history WHERE userId = :userId ORDER BY createdAt DESC LIMIT :limit")
    suspend fun getUniqueQueries(userId: String, limit: Int = 10): List<String>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertSearch(search: SearchHistoryEntity)

    @Query("UPDATE search_history SET selectedPhotoId = :photoId WHERE id = :searchId")
    suspend fun updateSelectedPhoto(searchId: String, photoId: String)

    @Query("DELETE FROM search_history WHERE userId = :userId")
    suspend fun clearHistory(userId: String)

    @Query("DELETE FROM search_history WHERE userId = :userId AND createdAt < datetime('now', '-30 days')")
    suspend fun deleteOldHistory(userId: String)
}
