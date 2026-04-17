package com.uae.metalprice.ui

import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.uae.metalprice.data.MetalPriceRepository
import com.uae.metalprice.data.models.MetalUiModel
import com.uae.metalprice.data.models.UiState
import kotlinx.coroutines.launch

class MainViewModel : ViewModel() {

    private val repository = MetalPriceRepository()

    private val _goldState = MutableLiveData<UiState<MetalUiModel>>(UiState.Loading)
    val goldState: LiveData<UiState<MetalUiModel>> = _goldState

    private val _silverState = MutableLiveData<UiState<MetalUiModel>>(UiState.Loading)
    val silverState: LiveData<UiState<MetalUiModel>> = _silverState

    private val _isRefreshing = MutableLiveData(false)
    val isRefreshing: LiveData<Boolean> = _isRefreshing

    init {
        fetchAllPrices()
    }

    fun fetchAllPrices() {
        _isRefreshing.value = true
        _goldState.value = UiState.Loading
        _silverState.value = UiState.Loading

        viewModelScope.launch {
            val goldJob = launch {
                _goldState.postValue(repository.getGoldPrice())
            }
            val silverJob = launch {
                _silverState.postValue(repository.getSilverPrice())
            }
            goldJob.join()
            silverJob.join()
            _isRefreshing.postValue(false)
        }
    }
}
