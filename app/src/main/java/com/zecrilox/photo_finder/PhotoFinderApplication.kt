package com.zecrilox.photo_finder

import android.app.Application
import android.app.NotificationChannel
import android.app.NotificationManager
import android.os.Build
import com.zecrilox.photo_finder.util.Constants
import dagger.hilt.android.HiltAndroidApp

@HiltAndroidApp
class PhotoFinderApplication : Application() {

    override fun onCreate() {
        super.onCreate()
        createNotificationChannels()
    }

    private fun createNotificationChannels() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val indexingChannel = NotificationChannel(
                Constants.NOTIFICATION_CHANNEL_ID_INDEXING,
                Constants.NOTIFICATION_CHANNEL_NAME_INDEXING,
                NotificationManager.IMPORTANCE_LOW
            ).apply {
                description = "Shows progress when indexing photos"
            }

            val notificationManager = getSystemService(NotificationManager::class.java)
            notificationManager.createNotificationChannel(indexingChannel)
        }
    }
}
