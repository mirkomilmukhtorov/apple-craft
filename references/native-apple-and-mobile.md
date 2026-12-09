# Native Apple HIG, Liquid Glass, SwiftUI & Cross-Platform Parity

Unified native design and implementation guide covering Apple HIG, **Liquid Glass** (WWDC25 / iOS 26 / macOS Tahoe), SF Symbols, `.sensoryFeedback` haptics, macOS native ergonomics, iOS Live Activities, folding/resizable displays (iOS 26/27), and Jetpack Compose parity.

For a ready-to-drop SwiftUI starter file, copy [../templates/AppleTheme.swift](../templates/AppleTheme.swift).

---

## 1. The Native Slop Test

Would a fluent iPhone/Mac user trust this app, or pause at off-spec controls?
- **Never port a website onto iOS:** No custom web-style top nav bars, no disabled left-edge swipe-back gesture, no hover-only affordances, no custom scroll/tab bars that break safe areas.
- Default to platform controls (`NavigationStack`, `NavigationSplitView`, `TabView`, `Form`, `LabeledContent`, `ContentUnavailableView`, `.searchable()`, system sheets with `presentationDetents()`, SF Symbols).

---

## 2. Liquid Glass & Materials (iOS 26 / macOS Tahoe+)

Shipped across iOS 26, iPadOS 26, macOS Tahoe, watchOS 26, tvOS 26, and visionOS 26 (WWDC25 session 219).

### Concrete SwiftUI Patterns (`#available(iOS 26, macOS 26, *)`)

```swift
import SwiftUI

struct FloatingGlassControls: View {
    @Namespace private var glassNS
    @State private var expanded = false

    var body: some View {
        // GlassEffectContainer lets neighboring glass elements blend and morph smoothly
        GlassEffectContainer(spacing: 12) {
            HStack(spacing: 12) {
                Button("Filter", systemImage: "line.3.horizontal.decrease") {
                    withAnimation(AppleMotion.standard) { expanded.toggle() }
                }
                .padding(.horizontal, 16)
                .frame(minHeight: 44)
                .glassEffect(.regular.interactive(), in: .capsule)
                .glassEffectID("filter", in: glassNS)

                if expanded {
                    Button("Sort", systemImage: "arrow.up.arrow.down") { }
                        .padding(.horizontal, 16)
                        .frame(minHeight: 44)
                        .glassEffect(.regular.interactive(), in: .capsule)
                        .glassEffectID("sort", in: glassNS)
                }
            }
        }
    }
}
```

### Liquid Glass Do & Don't
| Do | Don't |
| --- | --- |
| Apply `.glassEffect()` to **navigation, floating toolbars, pills, and controls** floating *above* content | Never put Liquid Glass on scrolling list rows, content cards, or body backgrounds |
| Group adjacent glass controls inside `GlassEffectContainer` so reflections & morphing stay physically unified | Never stack a translucent glass surface on top of another glass surface |
| Apply subtle tint (`.regular.tint(.accentColor).interactive()`) only to the single primary floating action | Never tint every floating pill—it kills hierarchy |
| Test legibility over busy scrolling photography AND with **Reduce Transparency** enabled | Never ship flat gray text over glass without vibrancy (`.primary` / `.secondary`) |

---

## 3. SF Symbols & Haptic Craft

### SF Symbols Rules
- Always use `Label("Share", systemImage: "square.and.arrow.up")` over manual `HStack { Image; Text }` so baseline alignment and Dynamic Type scaling stay automatic.
- Pick deliberate rendering modes: `.monochrome` (toolbars/navigation), `.hierarchical` (depth without noise), `.palette` (2-color semantic accents), `.multicolor` (weather, status badges).
- Use native symbol transitions for stateful icons:
  ```swift
  Button("Copy link", systemImage: copied ? "checkmark" : "link") { copied = true }
      .contentTransition(.symbolEffect(.replace))
      .sensoryFeedback(.success, trigger: copied)
  ```
- Use `.symbolEffect(.bounce, value: count)` sparingly on meaningful commits—never perpetual looping effects.

### Haptics (`.sensoryFeedback`)
- Selection/picker ticks → `.sensoryFeedback(.selection, trigger: selectedTab)`
- Primary commit / toggle → `.sensoryFeedback(.impact(weight: .light), trigger: committed)`
- Server-confirmed success → `.sensoryFeedback(.success, trigger: confirmedID)` (never fire optimistically before server confirmation)
- Validation error / rejection → `.sensoryFeedback(.error, trigger: errorCount)`

---

## 4. Platform Ergonomics (iOS, macOS, visionOS, watchOS)

| Feature | iOS (iPhone) | macOS | visionOS | watchOS |
| --- | --- | --- | --- | --- |
| **Navigation** | Tab Bar / Nav Stack (thumb zone) | Sidebar / Menu Bar | Ornaments / Sidebars | Vertical Crown scroll |
| **Input** | Touch / Voice | Pointer / Trackpad / `Cmd` shortcuts | Eyes (gaze) + Hands | Crown / quick taps |
| **Core rule** | Safe areas, 44pt targets, Live Activities | Multi-window, Split View, standard menus | Z-axis depth, gaze hover feedback | 2–5s glanceable cards, full-bleed visuals |

### macOS Native Polish
- Use `NavigationSplitView` for sidebar-driven apps with native translucent sidebar materials.
- Expose a dedicated `Settings { SettingsView() }` scene (`⌘,`) instead of stuffing preferences into a modal.
- Provide standard macOS menu bar commands and shortcuts: `⌘K` Quick Open/Command, `⌘F` Find, `⌘N` New, `⌘,` Settings, `⌘Z` / `⇧⌘Z` Undo/Redo, `⌘⌫` Delete.
- Support window resizing, full keyboard navigation, and hover tooltips without blocking primary actions.

### iOS Native Polish
- **Live Activities & Dynamic Island:** Keep compact leading/trailing slots to 1 icon + 1 short metric (e.g., timer or ETA); reserve expanded view for status + 1–2 essential actions. Never cram prose into the Island.
- **Native gestures:** Use `.swipeActions` on list rows (destructive trailing with `allowsFullSwipe: false` when irreversible), `.contextMenu` with rich previews, and `.refreshable` for pull-to-refresh.
- **Privacy curtain:** Overlay a calm blur/brand cover whenever `@Environment(\.scenePhase) != .active` on screens containing personal, financial, or health data so the App Switcher snapshot never leaks sensitive details.
- **Keyboard ergonomics:** Hide or step aside persistent bottom bars while a text field has focus when they would crowd the active field above the keyboard.

---

## 5. Typography, Color & Spacing (Native Apple)

- **San Francisco carries the UI:** Use system Dynamic Type styles (`.largeTitle`, `.title2`, `.headline`, `.body`, `.subheadline`, `.footnote`). Never hardcode fixed point sizes or use `.caption2` for critical info. Body is `17pt`; floor is `11pt`.
- **Use `.bold()` over `.fontWeight(.bold)`** so Bold Text accessibility settings work properly.
- **8pt spacing rhythm:** `8 / 16 / 24 / 32 pt`; standard screen margins `16–20 pt`.
- **44×44 pt minimum tap target:** Expand smaller visual controls (`32–36 pt`) to `44×44 pt` via padding + `.contentShape(...)`.
- **Semantic & adaptive colors:** Define light + dark + high-contrast (`accessibilityContrast == .high`) color roles in one shared `Theme` enum. Never use deprecated `.foregroundColor()` (use `.foregroundStyle()`).
- **Image edges & accessibility:** Frame photos with pure black `7–8%` (light) / pure white `10%` (dark). Hide decorative photos via `Image(decorative:)` or image-level `.accessibilityHidden(true)`. Hide static skeletons from VoiceOver (no shimmer loops).

---

## 6. Resizable Windows & Folding Displays (iOS 26 / iOS 27+)

Treat window dimensions as continuously resizable throughout a scene's lifetime:

- **Never use `UIScreen.main`:** Use `containerRelativeFrame()`, `visualEffect()`, `GeometryReader`, and `@Environment(\.displayScale)`.
- **Adapt by size class, never idiom or orientation:** Test `@Environment(\.horizontalSizeClass) == .regular` (never `!= .compact`, since size classes are optional). Preserve identical features across compact and regular widths.
- **Keep navigation/selection state above size-class branches** so resizing or folding never resets user state.
- **Flexible layouts:** Use `ViewThatFits` (horizontal row → vertical fallback) and scrollable roots on onboarding/auth/checkout screens so compact outer displays never clip bottom actions.
- **Concentric corners (iOS 26+):** Use `ConcentricRectangle()` for shapes hugging a screen or sheet edge; keep `RoundedRectangle(cornerRadius:)` for interior controls/cards (`.continuous` is default).
- **Safe areas & bars:** Never guess fixed bottom padding for tab bars or home indicators. On iOS 26+, attach custom bars with `.safeAreaBar()` (fallback: `.safeAreaInset(edge: .bottom)`). Extend edge-to-edge hero imagery behind sidebars with `.backgroundExtensionEffect()`.
- **Adaptive tabs, toolbars & fold geometry (iOS 27 / 27.1+):**
  - Provide both title and icon on tab/toolbar buttons so adaptive vertical bars work automatically.
  - Combine `.tabViewStyle(.sidebarAdaptable)` + `.defaultTabBarPlacement(.sidebar)` for wide displays.
  - Prefer system sheets (`presentationDetents()`), `inspector(isPresented:)`, and `.presentationPlacement(.trailing)` on wide windows so presentations automatically clear fold creases.
  - For custom full-screen layouts on iOS 27.1+, inspect `reservedRegions(kind: .division)` (fold) and `reservedRegions(kind: .occlusion)` (cameras) from `GeometryProxy`.

---

## 7. Cross-Platform Android (Jetpack Compose) Parity

- Mirror critically damped springs (`Spring.DampingRatioNoBouncy`, `StiffnessMedium` / `460f`); reserve `0.78f` damping strictly for physical momentum moments.
- Honor `Settings.Global.ANIMATOR_DURATION_SCALE == 0f` (`snap()` or short fade).
- Enforce `48dp` minimum touch targets, edge-to-edge `WindowInsets`, hairline surface separation, and tabular numerals (`fontFeatureSettings = "tnum"`).

---

## 8. Native Verification (Simulator & Accessibility)

Capture real Simulator evidence—never judge native iOS from a browser mockup:

```bash
xcrun simctl list devices booted
xcrun simctl io <UDID> screenshot /tmp/screen-light.png
xcrun simctl ui <UDID> appearance dark
xcrun simctl io <UDID> screenshot /tmp/screen-dark.png
```

Always check: (1) Light + Dark + Increased Contrast, (2) Accessibility Large Dynamic Type (zero clipped labels), (3) VoiceOver labels, hints, and decorative-image hiding, (4) Reduce Motion & Reduce Transparency, (5) compact/regular widths, rotation, and RTL.
