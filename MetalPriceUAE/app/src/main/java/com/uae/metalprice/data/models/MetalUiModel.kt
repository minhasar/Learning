package com.uae.metalprice.data.models

data class MetalUiModel(
    val metalName: String,
    val metalSymbol: String,
    val pricePerOunce: Double,
    val priceGram24k: Double,
    val priceGram22k: Double,
    val priceGram21k: Double,
    val priceGram18k: Double,
    val change: Double,
    val changePercent: Double,
    val highPrice: Double,
    val lowPrice: Double,
    val openPrice: Double,
    val lastUpdated: String
)

sealed class UiState<out T> {
    object Loading : UiState<Nothing>()
    data class Success<T>(val data: T) : UiState<T>()
    data class Error(val message: String) : UiState<Nothing>()
}
