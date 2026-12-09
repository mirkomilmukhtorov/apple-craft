package design.applecraft

import android.provider.Settings
import androidx.compose.animation.core.Spring
import androidx.compose.animation.core.SpringSpec
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.snap
import androidx.compose.animation.core.spring
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.waitForUpOrCancellation
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.composed
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.unit.dp

/**
 * apple-craft Jetpack Compose starter (drop-in Android parity)
 * Mirrors WWDC critically damped springs, 48dp touch targets, concentric radii,
 * tactile press scale (0.96f), tabular numerals, and system reduced-motion respect.
 */
object AppleMotion {
    /** Default critically damped press & control spring (zero sloppy overshoot). */
    fun <T> tactileSpring(): SpringSpec<T> = spring(
        dampingRatio = Spring.DampingRatioNoBouncy,
        stiffness = Spring.StiffnessMedium,
    )

    /** Crisp state transitions: segmented pill tabs, chip badges, icon swaps. */
    fun <T> snappySpring(): SpringSpec<T> = spring(
        dampingRatio = Spring.DampingRatioNoBouncy,
        stiffness = 460f,
    )

    /** Smooth panel disclosures and progress tracks. */
    fun <T> panelSpring(): SpringSpec<T> = spring(
        dampingRatio = Spring.DampingRatioNoBouncy,
        stiffness = 300f,
    )

    /** Reserved strictly for momentum-driven interactions (flick/drag release). */
    fun <T> momentumSpring(): SpringSpec<T> = spring(
        dampingRatio = 0.78f,
        stiffness = 420f,
    )

    const val FAST_FADE_MS = 180
    const val STANDARD_FADE_MS = 260
}

object AppleMetrics {
    val SpacingXS = 8.dp
    val SpacingSM = 12.dp
    val SpacingMD = 16.dp
    val SpacingLG = 24.dp
    val SpacingXL = 32.dp

    val RadiusControl = 8.dp
    val RadiusCard = 12.dp
    val RadiusPanel = 16.dp
    val RadiusFeature = 24.dp

    /** Android accessibility minimum interactive touch target (matches iOS 44pt). */
    val MinTouchTarget = 48.dp
}

/** Reads Android global Animator Duration Scale so Reduce Motion is honored cleanly. */
@Composable
fun rememberReducedMotion(): Boolean {
    val context = LocalContext.current
    return remember(context) {
        val scale = runCatching {
            Settings.Global.getFloat(
                context.contentResolver,
                Settings.Global.ANIMATOR_DURATION_SCALE,
                1f,
            )
        }.getOrDefault(1f)
        scale == 0f
    }
}

/** Applies tabular numerals (`tnum`) for prices, counters, timers, and data tables. */
fun TextStyle.appleTabular(): TextStyle = copy(fontFeatureSettings = "tnum")

/**
 * Tactile pointer-down press feedback (0.96f scale) mirroring Apple press physics.
 * Automatically disables scaling when Android animator scale is 0.
 */
fun Modifier.applePressable(
    enabled: Boolean = true,
    pressedScale: Float = 0.96f,
): Modifier = composed {
    val reducedMotion = rememberReducedMotion()
    var pressed by remember { mutableStateOf(false) }
    val scale by animateFloatAsState(
        targetValue = if (pressed && enabled && !reducedMotion) pressedScale.coerceAtLeast(0.95f) else 1f,
        animationSpec = if (reducedMotion) snap() else AppleMotion.tactileSpring(),
        label = "applePressableScale",
    )

    this
        .graphicsLayer {
            scaleX = scale
            scaleY = scale
        }
        .pointerInput(enabled) {
            if (!enabled) return@pointerInput
            awaitPointerEventScope {
                while (true) {
                    awaitFirstDown(requireUnconsumed = false)
                    pressed = true
                    waitForUpOrCancellation()
                    pressed = false
                }
            }
        }
}
