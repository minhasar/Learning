package com.uae.metalprice.utils

import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.TimeZone

object DateUtils {

    fun formatTimestamp(timestamp: Long): String {
        val sdf = SimpleDateFormat("dd MMM yyyy, hh:mm a", Locale.ENGLISH)
        sdf.timeZone = TimeZone.getTimeZone("Asia/Dubai")
        return sdf.format(Date(timestamp * 1000))
    }

    fun getCurrentTimeUAE(): String {
        val sdf = SimpleDateFormat("dd MMM yyyy, hh:mm a z", Locale.ENGLISH)
        sdf.timeZone = TimeZone.getTimeZone("Asia/Dubai")
        return sdf.format(Date())
    }
}
