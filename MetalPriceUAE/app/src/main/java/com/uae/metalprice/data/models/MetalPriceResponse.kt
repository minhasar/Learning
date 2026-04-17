package com.uae.metalprice.data.models

import com.google.gson.annotations.SerializedName

data class MetalPriceResponse(
    @SerializedName("timestamp") val timestamp: Long,
    @SerializedName("metal") val metal: String,
    @SerializedName("currency") val currency: String,
    @SerializedName("exchange") val exchange: String,
    @SerializedName("symbol") val symbol: String,
    @SerializedName("prev_close_price") val prevClosePrice: Double,
    @SerializedName("open_price") val openPrice: Double,
    @SerializedName("low_price") val lowPrice: Double,
    @SerializedName("high_price") val highPrice: Double,
    @SerializedName("open_time") val openTime: Long,
    @SerializedName("price") val price: Double,
    @SerializedName("ch") val change: Double,
    @SerializedName("chp") val changePercent: Double,
    @SerializedName("ask") val ask: Double,
    @SerializedName("bid") val bid: Double,
    @SerializedName("price_gram_24k") val priceGram24k: Double,
    @SerializedName("price_gram_22k") val priceGram22k: Double,
    @SerializedName("price_gram_21k") val priceGram21k: Double,
    @SerializedName("price_gram_18k") val priceGram18k: Double
)
