# Native Apple HIG, Liquid Glass, SwiftUI & Cross-Platform Parity

Unified native design and implementation guide combining Apple HIG (including Liquid Glass from WWDC25 / iOS 26 / macOS Tahoe), modern SwiftUI patterns (iOS 26/27 & folding displays), tactile SwiftUI button/motion primitives, and Jetpack Compose parity.

---

## 1. The Native Slop Test

Would a fluent iPhone/Mac user trust this app, or pause at off-spec controls?
- **Never port a website onto iOS:** No custom web-style top nav bars, no disabled left-edge swipe-back gesture, no hover-only affordances, no custom scroll/tab bars that break safe areas.
- Default to platform controls (`NavigationStack`, `NavigationSplitView`, `TabView`, `Form`, `LabeledContent`, `ContentUnavailableView`, `.searchable()`, system sheets with `presentationDetents()`, SF Symbols). Depart only when the user gains something genuinely better.

---

## 2. Liquid Glass & Materials (iOS 26 / macOS Tahoe+)

Announced at WWDC25 (session 219) and shipped with iOS 26 / iPadOS 26 / macOS Tahoe / watchOS 26 / visionOS 26. Apply in SwiftUI via `.glassEffect(...)` (guarded by `#available` when supporting earlier deployment targets):

- **Hierarchy between content and controls:** Glass is for floating navigation, toolbars, pills, and controls—not content containers stacked on top of glass.
- **Material weights:**
  - *Ultra-Thin*: compact floating bars, pills, tab overlays.
  - *Thin*: menus, popovers, sidebars.
  - *Thick*: structural window chrome (macOS).
- **Vibrancy & legibility:** Always pair translucent chrome with semantic vibrant styles (`.primary`, `.secondary` hierarchical `foregroundStyle`) and verify contrast against the *busiest* scrolling content underneath AND with **Reduce Transparency** enabled.

---

## 3. Platform Ergonomics

| Feature | iOS (iPhone) | macOS | visionOS | watchOS |
| --- | --- | --- | --- | --- |
| **Navigation** | Tab Bar / Nav Stack (thumb zone) | Sidebar / Menu Bar | Ornaments / Sidebars | Vertical Crown scroll |
| **Input** | Touch / Voice | Pointer / Trackpad / `Cmd` shortcuts | Eyes (gaze) + Hands | Crown / quick taps |
| **Core rule** | Safe areas, 44pt targets, Live Activities / Dynamic Island | Multi-window, Split View, standard File/Edit/View menus | Z-axis depth, gaze hover feedback | 2–5s glanceable cards, full-bleed visuals |

---

## 4. Typography, Color & Spacing (Native Apple)

- **San Francisco carries the UI:** Use system Dynamic Type text styles (`.largeTitle`, `.title2`, `.headline`, `.body`, `.subheadline`, `.footnote`). Never hardcode fixed point sizes or use `.caption2` for critical text. Body is `17pt`; absolute floor is `11pt`.
- **Use `.bold()` over `.fontWeight(.bold)`** so the system adapts to Bold Text accessibility settings.
- **8pt spacing rhythm:** `8 / 16 / 24 / 32 pt` (standard margins `16–20 pt`).
- **44×44 pt minimum tap target:** Even when a painted icon or stepper button is `32–36 pt`, expand its hit region to `44×44 pt` via padding + `.contentShape(...)`.
- **Semantic & adaptive colors:** Define light + dark + high-contrast (`accessibilityContrast == .high`) color roles in one shared `Theme` enum (using SwiftUI `Color` or asset catalog colors). Keep `primary` tint for interactive affordances only; never rely on color alone for status.
- **Image edges & product stages:** Frame photos with pure black `7–8%` (light) / pure white `10%` (dark). Mark decorative photos with `Image(decorative:)` or image-level `.accessibilityHidden(true)`—never place badges or raw text directly over product photos.

---

## 5. Resizable Windows & Folding Displays (iOS 26 / iOS 27+)

Treat window dimensions as continuously resizable throughout a scene's lifetime (iPad multitasking + folding iPhone form factors that transition between compact outer and regular inner displays):

- **Never use `UIScreen.main`:** Use `containerRelativeFrame()`, `visualEffect()`, `GeometryReader`, and `@Environment(\.displayScale)`.
- **Adapt by size class, never device idiom or orientation:** Check `@Environment(\.horizontalSizeClass) == .regular` (never `!= .compact`, since size classes are optional). Preserve identical features across compact and regular widths—resizing or folding must never hide functionality.
- **Keep navigation/selection state above size-class branches** so window resizing or folding does not reset user state.
- **Flexible layouts:** Use `ViewThatFits` (e.g., horizontal row falling back to vertical stack) and scroll containers on auth/checkout/onboarding screens so shorter outer displays never clip bottom actions.
- **Concentric corners (iOS 26+):** Use `ConcentricRectangle()` for shapes hugging a screen or sheet edge; keep `RoundedRectangle(cornerRadius: ..., style: .continuous)` for interior controls/cards (`.continuous` is default in modern SwiftUI).
- **Safe areas & custom bars:**
  - Never hardcode bottom padding to guess tab-bar or home-indicator clearance.
  - On iOS 26+, attach custom floating control bars with `.safeAreaBar()`; fall back to `.safeAreaInset(edge: .bottom)` on earlier targets.
  - Extend hero imagery behind sidebars/vertical bars with `.backgroundExtensionEffect()` (iOS 26+).
- **Tabs & toolbars (iOS 27 / 27.1+):**
  - Prefer `TabView` and system toolbars with both text + icon (`Button("Save", systemImage: "checkmark", action: save)`) so adaptive vertical bars can relocate actions cleanly.
  - Combine `.tabViewStyle(.sidebarAdaptable)` + `.defaultTabBarPlacement(.sidebar)` for wide inner displays.
  - Use system sheets (`presentationDetents()`), `inspector(isPresented:)`, and `.presentationPlacement(.trailing)` on wide windows so presentations automatically avoid fold lines.
  - For full-screen custom layouts on iOS 27.1+, read `reservedRegions(kind: .division)` (fold) and `reservedRegions(kind: .occlusion)` (cameras) from `GeometryProxy`.

---

## 6. Production SwiftUI Starter (`AppleMotion` & Tactile Buttons)

```swift
import SwiftUI

enum AppleMotion {
    static let press    = Animation.spring(response: 0.22, dampingFraction: 1.0)
    static let release  = Animation.spring(response: 0.38, dampingFraction: 1.0)
    static let standard = Animation.spring(response: 0.36, dampingFraction: 1.0)
    static let gentle   = Animation.spring(response: 0.50, dampingFraction: 1.0)
    static let momentum = Animation.spring(response: 0.42, dampingFraction: 0.78)
    static let fade     = Animation.easeOut(duration: 0.20)
}

/// Primary tactile button: 52pt min height, Dynamic Type wrapping, 0.96 press scale, Reduce Motion safe.
struct ApplePrimaryButtonStyle: ButtonStyle {
    var accent: Color = .accentColor
    @Environment(\.isEnabled) private var enabled
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.dynamicTypeSize) private var textSize

    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.headline).tracking(-0.2)
            .lineLimit(textSize.isAccessibilitySize ? 4 : 2)
            .minimumScaleFactor(0.75)
            .multilineTextAlignment(.center)
            .fixedSize(horizontal: false, vertical: true)
            .padding(.horizontal, 20)
            .padding(.vertical, textSize.isAccessibilitySize ? 10 : 6)
            .frame(maxWidth: .infinity, minHeight: 52)
            .foregroundStyle(enabled ? Color.white : Color.secondary)
            .background(
                RoundedRectangle(cornerRadius: 12)
                    .fill(enabled ? accent.opacity(configuration.isPressed ? 0.86 : 1) : Color.secondary.opacity(0.15))
            )
            .contentShape(RoundedRectangle(cornerRadius: 12))
            .scaleEffect(configuration.isPressed && enabled && !reduceMotion ? 0.96 : 1)
            .animation(
                reduceMotion ? nil : (configuration.isPressed ? AppleMotion.press : AppleMotion.release),
                value: configuration.isPressed
            )
    }
}
```

### SwiftUI Hygiene Quick Checks
- Use `.foregroundStyle()` (not deprecated `.foregroundColor()`).
- Prefer `Label("Title", systemImage: "...")` over manual `HStack { Image(...); Text(...) }`.
- Use `ContentUnavailableView` / `ContentUnavailableView.search` for empty states.
- Give icon-only controls explicit labels: `Button("Add item", systemImage: "plus", action: add)`.
- Trigger haptics only on **server-confirmed** or real physical state changes—never optimistic success.
- Hide static skeleton placeholders from VoiceOver (no shimmer loops).

---

## 7. Cross-Platform Android (Jetpack Compose) Parity

When shipping an Android companion app alongside iOS/Web:
- Mirror the same critically damped springs (`Spring.DampingRatioNoBouncy`, `StiffnessMedium` / `460f`) and reserve `0.78f` damping strictly for momentum moments.
- Honor system `Settings.Global.ANIMATOR_DURATION_SCALE == 0f` (`snap()` or short fade).
- Enforce `48dp` minimum touch targets, edge-to-edge window insets (`WindowInsets`), hairline surface hierarchy, and tabular numerals (`fontFeatureSettings = "tnum"`).

---

## 8. Native Verification (Simulator & Accessibility)

Capture real Simulator evidence—never judge native iOS from a browser mockup:

```bash
xcrun simctl list devices booted
xcrun simctl io <UDID> screenshot /tmp/screen-light.png
xcrun simctl ui <UDID> appearance dark
xcrun simctl io <UDID> screenshot /tmp/screen-dark.png
```

Always check:
1. Light Mode + Dark Mode + Increased Contrast.
2. Large Accessibility Dynamic Type sizes (no clipped labels or crushed cards).
3. VoiceOver labels, hints, adjustable steppers, and decorative-image hiding.
4. Reduce Motion & Reduce Transparency.
5. Resizable / multi-display layouts: compact outer display, unfolded regular display, rotation, and RTL.
