package com.zecrilox.photo_finder.domain.model

import java.util.Date

data class Photo(
    val id: String,
    val userId: String,
    val originalUri: String,
    val thumbnailUri: String?,
    val fileSize: Long,
    val width: Int,
    val height: Int,
    val format: String,
    val timestamp: Date,
    val location: Location?,
    val cameraInfo: CameraInfo?,
    val tags: List<String>,
    val embeddingId: String?,
    val indexedAt: Date?,
    val indexingStatus: PhotoIndexingStatus
)

data class Location(
    val latitude: Double,
    val longitude: Double,
    val name: String?
)

data class CameraInfo(
    val make: String?,
    val model: String?
)

enum class PhotoIndexingStatus {
    PENDING,
    PROCESSING,
    INDEXED,
    FAILED
}
