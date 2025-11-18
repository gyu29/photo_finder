package com.zecrilox.photo_finder.data.local.dao

import androidx.room.*
import com.zecrilox.photo_finder.data.local.entity.PhotoEntity
import com.zecrilox.photo_finder.data.local.entity.IndexingStatus
import kotlinx.coroutines.flow.Flow
import java.util.Date

@Dao
interface PhotoDao {
    @Query("SELECT * FROM photos WHERE userId = :userId ORDER BY timestamp DESC")
    fun getAllPhotos(userId: String): Flow<List<PhotoEntity>>

    @Query("SELECT * FROM photos WHERE userId = :userId ORDER BY timestamp DESC LIMIT :limit OFFSET :offset")
    suspend fun getPhotosPaginated(userId: String, limit: Int, offset: Int): List<PhotoEntity>

    @Query("SELECT * FROM photos WHERE id = :photoId")
    suspend fun getPhotoById(photoId: String): PhotoEntity?

    @Query("SELECT * FROM photos WHERE userId = :userId AND indexingStatus = :status")
    fun getPhotosByStatus(userId: String, status: IndexingStatus): Flow<List<PhotoEntity>>

    @Query("SELECT COUNT(*) FROM photos WHERE userId = :userId")
    fun getTotalPhotosCount(userId: String): Flow<Int>

    @Query("SELECT COUNT(*) FROM photos WHERE userId = :userId AND indexingStatus = 'INDEXED'")
    fun getIndexedPhotosCount(userId: String): Flow<Int>

    @Query("SELECT COUNT(*) FROM photos WHERE userId = :userId AND indexingStatus = 'PENDING'")
    fun getPendingPhotosCount(userId: String): Flow<Int>

    @Query("SELECT * FROM photos WHERE userId = :userId AND indexingStatus = 'PENDING' LIMIT :limit")
    suspend fun getPendingPhotos(userId: String, limit: Int): List<PhotoEntity>

    @Query("SELECT * FROM photos WHERE userId = :userId AND timestamp BETWEEN :startDate AND :endDate ORDER BY timestamp DESC")
    suspend fun getPhotosByDateRange(userId: String, startDate: Date, endDate: Date): List<PhotoEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertPhoto(photo: PhotoEntity)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertPhotos(photos: List<PhotoEntity>)

    @Update
    suspend fun updatePhoto(photo: PhotoEntity)

    @Query("UPDATE photos SET indexingStatus = :status, embeddingId = :embeddingId, indexedAt = :indexedAt, updatedAt = :updatedAt WHERE id = :photoId")
    suspend fun updateIndexingStatus(
        photoId: String,
        status: IndexingStatus,
        embeddingId: String? = null,
        indexedAt: Date? = null,
        updatedAt: Date = Date()
    )

    @Query("DELETE FROM photos WHERE id = :photoId")
    suspend fun deletePhoto(photoId: String)

    @Query("DELETE FROM photos WHERE userId = :userId")
    suspend fun deleteAllUserPhotos(userId: String)

    @Query("SELECT SUM(fileSize) FROM photos WHERE userId = :userId")
    suspend fun getTotalStorageUsed(userId: String): Long?
}
