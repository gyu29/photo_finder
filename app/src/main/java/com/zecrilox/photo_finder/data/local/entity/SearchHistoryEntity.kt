package com.zecrilox.photo_finder.data.local.entity

import androidx.room.Entity
import androidx.room.PrimaryKey
import java.util.Date

@Entity(tableName = "search_history")
data class SearchHistoryEntity(
    @PrimaryKey
    val id: String,
    val userId: String,
    val query: String,
    val resultCount: Int,
    val selectedPhotoId: String? = null,
    val searchDurationMs: Long,
    val createdAt: Date = Date()
)
