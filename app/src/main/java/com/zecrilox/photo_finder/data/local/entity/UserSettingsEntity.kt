package com.zecrilox.photo_finder.data.local.entity

import androidx.room.Entity
import androidx.room.PrimaryKey
import java.util.Date

@Entity(tableName = "user_settings")
data class UserSettingsEntity(
    @PrimaryKey
    val userId: String,
    val language: String = "auto", // "auto", "ko", "en"
    val processingMode: String = "cloud", // "cloud", "on-device"
    val autoIndexEnabled: Boolean = true,
    val indexOnWifiOnly: Boolean = true,
    val indexOnChargingOnly: Boolean = false,
    val notificationsEnabled: Boolean = true,
    val darkModeEnabled: Boolean? = null, // null = system
    val updatedAt: Date = Date()
)
