package com.uae.metalprice.ui

import android.os.Bundle
import android.view.View
import androidx.activity.viewModels
import androidx.appcompat.app.AppCompatActivity
import com.google.android.material.snackbar.Snackbar
import com.uae.metalprice.R
import com.uae.metalprice.data.models.MetalUiModel
import com.uae.metalprice.data.models.UiState
import com.uae.metalprice.databinding.ActivityMainBinding
import com.uae.metalprice.databinding.CardMetalPriceBinding
import com.uae.metalprice.utils.DateUtils
import java.text.NumberFormat
import java.util.Locale

class MainActivity : AppCompatActivity() {

    private lateinit var binding: ActivityMainBinding
    private val viewModel: MainViewModel by viewModels()

    private val aedFormatter = NumberFormat.getNumberInstance(Locale.ENGLISH).apply {
        minimumFractionDigits = 2
        maximumFractionDigits = 2
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        setSupportActionBar(binding.toolbar)
        setupSwipeRefresh()
        observeViewModel()
    }

    private fun setupSwipeRefresh() {
        binding.swipeRefresh.setColorSchemeResources(
            R.color.gold_primary,
            R.color.silver_primary
        )
        binding.swipeRefresh.setOnRefreshListener {
            viewModel.fetchAllPrices()
        }
    }

    private fun observeViewModel() {
        viewModel.goldState.observe(this) { state ->
            handleMetalState(state, binding.goldCard, isGold = true)
        }

        viewModel.silverState.observe(this) { state ->
            handleMetalState(state, binding.silverCard, isGold = false)
        }

        viewModel.isRefreshing.observe(this) { refreshing ->
            binding.swipeRefresh.isRefreshing = refreshing
        }
    }

    private fun handleMetalState(
        state: UiState<MetalUiModel>,
        cardBinding: CardMetalPriceBinding,
        isGold: Boolean
    ) {
        when (state) {
            is UiState.Loading -> showLoadingState(cardBinding)
            is UiState.Success -> showSuccessState(cardBinding, state.data, isGold)
            is UiState.Error -> showErrorState(cardBinding, state.message)
        }
    }

    private fun showLoadingState(card: CardMetalPriceBinding) {
        card.loadingContainer.visibility = View.VISIBLE
        card.errorContainer.visibility = View.GONE
        // Keep karat prices hidden during load — show only the spinner
        card.karat24.root.visibility = View.INVISIBLE
        card.karat22.root.visibility = View.INVISIBLE
        card.karat21.root.visibility = View.INVISIBLE
        card.karat18.root.visibility = View.INVISIBLE
    }

    private fun showSuccessState(card: CardMetalPriceBinding, data: MetalUiModel, isGold: Boolean) {
        card.loadingContainer.visibility = View.GONE
        card.errorContainer.visibility = View.GONE
        card.karat24.root.visibility = View.VISIBLE
        card.karat22.root.visibility = View.VISIBLE
        card.karat21.root.visibility = View.VISIBLE
        card.karat18.root.visibility = View.VISIBLE

        // Header
        card.tvMetalName.text = data.metalName
        card.tvMetalSymbol.text = "${if (isGold) "XAU" else "XAG"} • AED"
        card.ivMetalIcon.setImageResource(
            if (isGold) R.drawable.ic_gold_coin else R.drawable.ic_silver_coin
        )

        // Update header background for silver
        if (!isGold) {
            card.cardHeader.setBackgroundColor(getColor(R.color.silver_dark))
        }

        // Price per ounce
        card.tvPriceOunce.text = "AED ${aedFormatter.format(data.pricePerOunce)}"

        // High / Low
        card.tvHighPrice.text = aedFormatter.format(data.highPrice)
        card.tvLowPrice.text = aedFormatter.format(data.lowPrice)

        // Change
        val changeSign = if (data.change >= 0) "+" else ""
        card.tvChange.text = "${changeSign}${aedFormatter.format(data.change)} AED"
        card.tvChangePercent.text = "${changeSign}${String.format("%.2f", data.changePercent)}%"

        val changeColor = if (data.change >= 0) getColor(R.color.green_positive)
                          else getColor(R.color.red_negative)
        card.tvChange.setTextColor(changeColor)
        card.tvChangePercent.setTextColor(changeColor)

        // Karat prices (only shown for gold; for silver show gram price only)
        if (isGold) {
            setKaratPrice(card.karat24, "24K", data.priceGram24k)
            setKaratPrice(card.karat22, "22K", data.priceGram22k)
            setKaratPrice(card.karat21, "21K", data.priceGram21k)
            setKaratPrice(card.karat18, "18K", data.priceGram18k)
        } else {
            // Silver: show per-gram price and unit info
            setKaratPrice(card.karat24, "Fine (999)", data.priceGram24k)
            setKaratPrice(card.karat22, "925 Sterling", data.priceGram22k)
            setKaratPrice(card.karat21, "900 Coin", data.priceGram21k)
            setKaratPrice(card.karat18, "800 Alloy", data.priceGram18k)
        }

        // Update last-updated banner
        binding.tvLastUpdated.text = getString(R.string.last_updated, data.lastUpdated)
    }

    private fun setKaratPrice(
        karatBinding: com.uae.metalprice.databinding.ItemKaratPriceBinding,
        label: String,
        price: Double
    ) {
        karatBinding.tvKaratLabel.text = label
        karatBinding.tvKaratPrice.text = "AED ${aedFormatter.format(price)}"
    }

    private fun showErrorState(card: CardMetalPriceBinding, message: String) {
        card.loadingContainer.visibility = View.GONE
        card.errorContainer.visibility = View.VISIBLE
        card.tvError.text = message
        card.btnRetry.setOnClickListener {
            viewModel.fetchAllPrices()
        }
        Snackbar.make(binding.root, message, Snackbar.LENGTH_LONG).show()
    }
}
