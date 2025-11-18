package com.zecrilox.photo_finder.data.remote

import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

object ApiConfig {
    // DigitalOcean Server Configuration
    private const val PRODUCTION_URL = "http://152.42.179.159:8000/api/"
    private const val LOCAL_URL = "http://10.0.2.2:8000/api/"  // For Android Emulator
    
    // Toggle for development/production
    private const val USE_PRODUCTION = true
    
    private val BASE_URL = if (USE_PRODUCTION) PRODUCTION_URL else LOCAL_URL
    
    private val loggingInterceptor = HttpLoggingInterceptor().apply {
        level = HttpLoggingInterceptor.Level.BODY
    }
    
    private val okHttpClient = OkHttpClient.Builder()
        .addInterceptor(loggingInterceptor)
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(30, TimeUnit.SECONDS)
        .writeTimeout(30, TimeUnit.SECONDS)
        .build()
    
    private val retrofit = Retrofit.Builder()
        .baseUrl(BASE_URL)
        .client(okHttpClient)
        .addConverterFactory(GsonConverterFactory.create())
        .build()
    
    fun getApiService(): ApiService {
        return retrofit.create(ApiService::class.java)
    }
}
