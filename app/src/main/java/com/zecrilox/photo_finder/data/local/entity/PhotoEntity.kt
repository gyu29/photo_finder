package com.zecrilox.photo_finder.data.local.entity

import androidx.room.Entity
import androidx.room.PrimaryKey
import androidx.room.TypeConverters
import com.zecrilox.photo_finder.data.local.converter.ListConverter
import java.util.Date

@Entity(tableName = "photos")
@TypeConverters(ListConverter::class)
data class PhotoEntity(
    @PrimaryKey
    val id: String,
    val userId: String,
    val originalUri: String,
    val thumbnailUri: String? = null,
    val fileSize: Long,
    val width: Int,
    val height: Int,
    val format: String,
    val timestamp: Date,
    val locationLat: Double? = null,
    val locationLng: Double? = null,
    val locationName: String? = null,
    val cameraMake: String? = null,
    val cameraModel: String? = null,
    val tags: List<String> = emptyList(),
    val embeddingId: String? = null,
    val indexedAt: Date? = null,
    val createdAt: Date = Date(),
    val updatedAt: Date = Date(),
    val indexingStatus: IndexingStatus = IndexingStatus.PENDING
)

enum class IndexingStatus {
    PENDING,
    PROCESSING,
    INDEXED,
    FAILED
}
