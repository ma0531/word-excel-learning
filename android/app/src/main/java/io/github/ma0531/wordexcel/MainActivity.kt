package io.github.ma0531.wordexcel

import android.annotation.SuppressLint
import android.content.ActivityNotFoundException
import android.content.Intent
import android.graphics.Color
import android.net.Uri
import android.os.Bundle
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.widget.FrameLayout
import androidx.activity.ComponentActivity
import androidx.activity.OnBackPressedCallback
import androidx.activity.SystemBarStyle
import androidx.activity.enableEdgeToEdge
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.webkit.WebViewAssetLoader
import androidx.webkit.WebViewClientCompat
import java.util.Locale

/**
 * Word・Excel学習サイトをアプリ内で表示する画面。
 *
 * サイト（Frozen-Flask で書き出した静的HTML）は app/src/main/assets/site/ に同梱しており、
 * オフラインでも動作する。WebViewAssetLoader で https://appassets.androidplatform.net/assets/...
 * として配信するため、学習の進み具合（localStorage）もアプリ内に保存される。
 */
class MainActivity : ComponentActivity() {

    private lateinit var webView: WebView

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        // サイトの背景は常に明るいので、端末がダークモードでもバーの文字は濃い色にする
        val barStyle = SystemBarStyle.light(Color.TRANSPARENT, Color.TRANSPARENT)
        enableEdgeToEdge(statusBarStyle = barStyle, navigationBarStyle = barStyle)
        super.onCreate(savedInstanceState)

        val assetLoader = WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        webView = WebView(this).apply {
            settings.javaScriptEnabled = true   // クイズの動作に必要
            settings.domStorageEnabled = true   // 学習の進み具合の保存に必要
            settings.allowFileAccess = false
            settings.allowContentAccess = false
            webViewClient = SiteClient(assetLoader)
        }
        // WebView 自身の余白（padding）は表示に反映されないため、外枠に入れて外枠側に余白を付ける
        val container = FrameLayout(this).apply {
            setBackgroundColor(Color.WHITE)
            addView(webView)
        }
        setContentView(container)

        // ステータスバー・ナビゲーションバー・カメラ穴・キーボードに内容が重ならないようにする
        ViewCompat.setOnApplyWindowInsetsListener(container) { view, insets ->
            val bars = insets.getInsets(
                WindowInsetsCompat.Type.systemBars() or
                    WindowInsetsCompat.Type.displayCutout() or
                    WindowInsetsCompat.Type.ime()
            )
            view.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            WindowInsetsCompat.CONSUMED
        }

        // 戻るボタンはページ履歴を戻る。最初のページならアプリを閉じる
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (webView.canGoBack()) {
                    webView.goBack()
                } else {
                    isEnabled = false
                    onBackPressedDispatcher.onBackPressed()
                }
            }
        })

        if (savedInstanceState != null) {
            webView.restoreState(savedInstanceState)
        } else {
            webView.loadUrl(startUrl())
        }
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        webView.saveState(outState)
    }

    /** 端末の言語が日本語以外なら英語版のトップを開く */
    private fun startUrl(): String {
        val page = if (Locale.getDefault().language == "ja") "index.html" else "en/index.html"
        return "$SITE_ROOT$page"
    }

    private inner class SiteClient(private val assetLoader: WebViewAssetLoader) : WebViewClientCompat() {

        override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? =
            assetLoader.shouldInterceptRequest(request.url)

        override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
            val url = request.url
            if (url.host == WebViewAssetLoader.DEFAULT_DOMAIN) {
                return false // アプリ内のページはそのまま表示
            }
            openExternal(url) // 公式サイトなどの外部リンクはブラウザで開く
            return true
        }
    }

    private fun openExternal(url: Uri) {
        try {
            startActivity(Intent(Intent.ACTION_VIEW, url))
        } catch (e: ActivityNotFoundException) {
            // ブラウザが見つからない場合は何もしない
        }
    }

    companion object {
        private const val SITE_ROOT = "https://${WebViewAssetLoader.DEFAULT_DOMAIN}/assets/site/"
    }
}
