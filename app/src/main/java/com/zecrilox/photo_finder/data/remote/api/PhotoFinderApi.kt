package com.zecrilox.photo_finder.data.remote.api

import com.zecrilox.photo_finder.data.remote.dto.*
import retrofit2.Response
import retrofit2.http.*

interface PhotoFinderApi {
    
    // Authentication
    @POST("api/auth/register")
    suspend fun register(@Body request: AuthRequest): Response<ApiResponse<AuthResponse>>
    
    @POST("api/auth/login")
    suspend fun login(@Body request: AuthRequest): Response<ApiResponse<AuthResponse>>
    
    @GET("api/user/profile")
    suspend fun getUserProfile(@Header("Authorization") token: String): Response<ApiResponse<UserProfile>>
    
    // Photo Management
    @POST("api/photos/upload")
    suspend fun uploadPhoto(
        @Header("Authorization") token: String,
        @Body request: PhotoUploadRequest
    ): Response<ApiResponse<PhotoUploadResponse>>
    
    @POST("api/photos/batch")
    suspend fun uploadPhotoBatch(
        @Header("Authorization") token: String,
        @Body request: BatchUploadRequest
    ): Response<ApiResponse<BatchUploadResponse>>
    
    @GET("api/photos/{id}")
    suspend fun getPhoto(
        @Header("Authorization") token: String,
        @Path("id") photoId: String
    ): Response<ApiResponse<PhotoUploadResponse>>
    
    @DELETE("api/photos/{id}")
    suspend fun deletePhoto(
        @Header("Authorization") token: String,
        @Path("id") photoId: String
    ): Response<ApiResponse<Unit>>
    
    @GET("api/photos/status/{batchId}")
    suspend fun getBatchStatus(
        @Header("Authorization") token: String,
        @Path("batchId") batchId: String
    ): Response<ApiResponse<BatchUploadResponse>>
    
    // Search
    @POST("api/search")
    suspend fun search(
        @Header("Authorization") token: String,
        @Body request: SearchRequest
    ): Response<ApiResponse<SearchResponse>>
    
    @POST("api/search/similar/{photoId}")
    suspend fun searchSimilar(
        @Header("Authorization") token: String,
        @Path("photoId") photoId: String,
        @Body request: SimilarSearchRequest
    ): Response<ApiResponse<SearchResponse>>
    
    @GET("api/search/history")
    suspend fun getSearchHistory(
        @Header("Authorization") token: String,
        @Query("limit") limit: Int = 50
    ): Response<ApiResponse<List<SearchHistoryEntity>>>
    
    @GET("api/search/suggestions")
    suspend fun getSearchSuggestions(
        @Header("Authorization") token: String
    ): Response<ApiResponse<List<String>>>
}

data class SearchHistoryEntity(
    val id: String,
    val query: String,
    val result_count: Int,
    val created_at: Long
)
