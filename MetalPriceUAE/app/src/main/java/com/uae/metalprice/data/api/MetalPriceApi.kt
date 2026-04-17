package com.uae.metalprice.data.api

import com.uae.metalprice.data.models.MetalPriceResponse
import retrofit2.Response
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.Path

interface MetalPriceApi {

    @GET("{metal}/AED")
    suspend fun getMetalPrice(
        @Path("metal") metal: String,
        @Header("x-access-token") apiKey: String
    ): Response<MetalPriceResponse>
}
