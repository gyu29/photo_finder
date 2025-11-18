package com.zecrilox.photo_finder.data.remote.dto

import com.google.gson.annotations.SerializedName

data class PhotoUploadRequest(
    @SerializedName("user_id")
    val userId: String,
    @SerializedName("photo_id")
    val photoId: String,
    @SerializedName("image_base64")
    val imageBase64: String,
    @SerializedName("metadata")
    val metadata: PhotoMetadata
)

data class PhotoMetadata(
    @SerializedName("original_uri")
    val originalUri: String,
    @SerializedName("file_size")
    val fileSize: Long,
    @SerializedName("width")
    val width: Int,
    @SerializedName("height")
    val height: Int,
    @SerializedName("format")
    val format: String,
    @SerializedName("timestamp")
    val timestamp: Long,
    @SerializedName("location_lat")
    val locationLat: Double? = null,
    @SerializedName("location_lng")
    val locationLng: Double? = null,
    @SerializedName("location_name")
    val locationName: String? = null,
    @SerializedName("camera_make")
    val cameraMake: String? = null,
    @SerializedName("camera_model")
    val cameraModel: String? = null
)

data class PhotoUploadResponse(
    @SerializedName("photo_id")
    val photoId: String,
    @SerializedName("embedding_id")
    val embeddingId: String,
    @SerializedName("tags")
    val tags: List<String>,
    @SerializedName("status")
    val status: String,
    @SerializedName("message")
    val message: String? = null
)

data class BatchUploadRequest(
    @SerializedName("user_id")
    val userId: String,
    @SerializedName("photos")
    val photos: List<PhotoUploadRequest>
)

data class BatchUploadResponse(
    @SerializedName("batch_id")
    val batchId: String,
    @SerializedName("total")
    val total: Int,
    @SerializedName("processed")
    val processed: Int,
    @SerializedName("failed")
    val failed: Int,
    @SerializedName("results")
    val results: List<PhotoUploadResponse>
)
