package com.uae.metalprice.data

import com.uae.metalprice.BuildConfig
import com.uae.metalprice.data.api.RetrofitClient
import com.uae.metalprice.data.models.MetalPriceResponse
import com.uae.metalprice.data.models.MetalUiModel
import com.uae.metalprice.data.models.UiState
import com.uae.metalprice.utils.DateUtils
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class MetalPriceRepository {

    private val api = RetrofitClient.instance

    // XAU = Gold, XAG = Silver
    suspend fun getGoldPrice(): UiState<MetalUiModel> = fetchMetalPrice("XAU", "Gold", "Au")
    suspend fun getSilverPrice(): UiState<MetalUiModel> = fetchMetalPrice("XAG", "Silver", "Ag")

    private suspend fun fetchMetalPrice(
        metalCode: String,
        metalName: String,
        metalSymbol: String
    ): UiState<MetalUiModel> = withContext(Dispatchers.IO) {
        try {
            val response = api.getMetalPrice(metalCode, BuildConfig.GOLD_API_KEY)
            if (response.isSuccessful) {
                val body = response.body()
                if (body != null) {
                    UiState.Success(body.toUiModel(metalName, metalSymbol))
                } else {
                    UiState.Error("Empty response from server")
                }
            } else {
                when (response.code()) {
                    401 -> UiState.Error("Invalid API key. Please check your GoldAPI key.")
                    429 -> UiState.Error("Rate limit exceeded. Please try again later.")
                    else -> UiState.Error("Server error: ${response.code()} - ${response.message()}")
                }
            }
        } catch (e: Exception) {
            UiState.Error("Network error: ${e.localizedMessage ?: "Unknown error"}")
        }
    }

    private fun MetalPriceResponse.toUiModel(name: String, symbol: String) = MetalUiModel(
        metalName = name,
        metalSymbol = symbol,
        pricePerOunce = price,
        priceGram24k = priceGram24k,
        priceGram22k = priceGram22k,
        priceGram21k = priceGram21k,
        priceGram18k = priceGram18k,
        change = change,
        changePercent = changePercent,
        highPrice = highPrice,
        lowPrice = lowPrice,
        openPrice = openPrice,
        lastUpdated = DateUtils.formatTimestamp(timestamp)
    )
}
