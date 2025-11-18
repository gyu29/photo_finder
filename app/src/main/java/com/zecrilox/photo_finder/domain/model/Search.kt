package com.zecrilox.photo_finder.domain.model

import java.util.Date

data class SearchQuery(
    val query: String,
    val filters: SearchFilter? = null
)

data class SearchFilter(
    val startDate: Date? = null,
    val endDate: Date? = null,
    val location: Location? = null,
    val radiusKm: Double? = null
)

data class PhotoSearchResult(
    val query: String,
    val results: List<SearchResultItem>,
    val resultCount: Int,
    val searchDurationMs: Long
)

data class SearchResultItem(
    val photo: Photo,
    val similarityScore: Float,
    val confidencePercentage: Int
)

data class SearchHistory(
    val id: String,
    val userId: String,
    val query: String,
    val resultCount: Int,
    val selectedPhotoId: String?,
    val searchDurationMs: Long,
    val createdAt: Date
)
