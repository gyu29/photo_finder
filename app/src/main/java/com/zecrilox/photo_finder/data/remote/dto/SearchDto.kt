package com.zecrilox.photo_finder.data.remote.dto

import com.google.gson.annotations.SerializedName

data class SearchRequest(
    @SerializedName("user_id")
    val userId: String,
    @SerializedName("query")
    val query: String,
    @SerializedName("limit")
    val limit: Int = 20,
    @SerializedName("filters")
    val filters: SearchFilters? = null
)

data class SearchFilters(
    @SerializedName("start_date")
    val startDate: Long? = null,
    @SerializedName("end_date")
    val endDate: Long? = null,
    @SerializedName("location_lat")
    val locationLat: Double? = null,
    @SerializedName("location_lng")
    val locationLng: Double? = null,
    @SerializedName("location_radius_km")
    val locationRadiusKm: Double? = null
)

data class SearchResponse(
    @SerializedName("query")
    val query: String,
    @SerializedName("result_count")
    val resultCount: Int,
    @SerializedName("search_duration_ms")
    val searchDurationMs: Long,
    @SerializedName("results")
    val results: List<SearchResult>
)

data class SearchResult(
    @SerializedName("photo_id")
    val photoId: String,
    @SerializedName("similarity_score")
    val similarityScore: Float,
    @SerializedName("confidence_percentage")
    val confidencePercentage: Int,
    @SerializedName("thumbnail_url")
    val thumbnailUrl: String?,
    @SerializedName("timestamp")
    val timestamp: Long,
    @SerializedName("tags")
    val tags: List<String>
)

data class SimilarSearchRequest(
    @SerializedName("user_id")
    val userId: String,
    @SerializedName("photo_id")
    val photoId: String,
    @SerializedName("limit")
    val limit: Int = 20
)
