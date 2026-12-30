package com.example.cocautofarm

import android.graphics.Bitmap
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.latin.TextRecognizerOptions

/**
 * OCR-only screen analysis helper.
 *
 * This class reads text from a Bitmap supplied by the app. It does not capture
 * the screen, tap controls, or automate gameplay. Screen capture must be started
 * separately by the user through Android's MediaProjection consent flow.
 */
object ScreenTextAnalyzer {
    private val recognizerDelegate = lazy {
        TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)
    }

    private val recognizer
        get() = recognizerDelegate.value

    fun analyze(
        bitmap: Bitmap,
        onComplete: (lines: List<String>, error: Exception?) -> Unit
    ) {
        val image = InputImage.fromBitmap(bitmap, 0)
        recognizer.process(image)
            .addOnSuccessListener { result ->
                val lines = result.textBlocks.flatMap { block ->
                    block.lines.map { line -> line.text }
                }
                onComplete(lines, null)
            }
            .addOnFailureListener { error ->
                onComplete(emptyList(), error)
            }
    }

    fun close() {
        if (recognizerDelegate.isInitialized()) {
            recognizer.close()
        }
    }
}
