package com.zecrilox.photo_finder.domain.model

data class User(
    val id: String,
    val email: String,
    val token: String,
    val refreshToken: String
)

data class UserSettings(
    val userId: String,
    val language: Language,
    val processingMode: ProcessingMode,
    val autoIndexEnabled: Boolean,
    val indexOnWifiOnly: Boolean,
    val indexOnChargingOnly: Boolean,
    val notificationsEnabled: Boolean,
    val darkModeEnabled: Boolean?
)

enum class Language {
    AUTO,
    KOREAN,
    ENGLISH
}

enum class ProcessingMode {
    CLOUD,
    ON_DEVICE
}

data class UserStats(
    val totalPhotos: Int,
    val indexedPhotos: Int,
    val pendingPhotos: Int,
    val storageUsedBytes: Long
)
