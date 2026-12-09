import SwiftUI
#if canImport(UIKit)
import UIKit
#endif

// MARK: - WWDC Critically Damped Motion Grammar

/// Unified Apple motion presets: critically damped (`dampingFraction: 1.0`) by default;
/// slight overshoot (`0.78`) reserved strictly for momentum-driven interactions.
public enum AppleMotion {
    /// Immediate touch-down press response.
    public static let press = Animation.spring(response: 0.22, dampingFraction: 1.0)
    /// Calm spring release after press.
    public static let release = Animation.spring(response: 0.38, dampingFraction: 1.0)
    /// Standard UI transitions (selection pill, disclosures, steppers).
    public static let standard = Animation.spring(response: 0.36, dampingFraction: 1.0)
    /// Larger surface shifts (panels, hero settles).
    public static let gentle = Animation.spring(response: 0.50, dampingFraction: 1.0)
    /// Flick or momentum-driven confirmations only.
    public static let momentum = Animation.spring(response: 0.42, dampingFraction: 0.78)
    /// Reduce Motion fallback cross-fade.
    public static let fade = Animation.easeOut(duration: 0.20)

    public static func resolve(_ animation: Animation, reduceMotion: Bool) -> Animation {
        reduceMotion ? fade : animation
    }
}

// MARK: - Concentric Shape Constants

public enum AppleMetrics {
    public static let spacingXS: CGFloat = 8
    public static let spacingSM: CGFloat = 12
    public static let spacingMD: CGFloat = 16
    public static let spacingLG: CGFloat = 24
    public static let spacingXL: CGFloat = 32

    public static let radiusControl: CGFloat = 10
    public static let radiusCard: CGFloat = 14
    public static let radiusPanel: CGFloat = 20

    /// Apple HIG minimum interactive hit target.
    public static let minTarget: CGFloat = 44
    public static let primaryButtonHeight: CGFloat = 52
}

// MARK: - Adaptive Semantic Palette Helper (iOS / iPadOS)

#if canImport(UIKit)
public enum ApplePalette {
    /// Resolves distinct Light, Dark, and High-Contrast hex roles dynamically.
    public static func adaptive(
        light: UInt32,
        dark: UInt32,
        highContrastLight: UInt32? = nil,
        highContrastDark: UInt32? = nil
    ) -> Color {
        Color(uiColor: UIColor { traits in
            let isDark = traits.userInterfaceStyle == .dark
            let isHigh = traits.accessibilityContrast == .high
            let hex: UInt32
            if isDark {
                hex = (isHigh ? highContrastDark : nil) ?? dark
            } else {
                hex = (isHigh ? highContrastLight : nil) ?? light
            }
            return UIColor(
                red: CGFloat((hex >> 16) & 0xFF) / 255,
                green: CGFloat((hex >> 8) & 0xFF) / 255,
                blue: CGFloat(hex & 0xFF) / 255,
                alpha: 1
            )
        })
    }

    /// Pure neutral image micro-outline (never tinted gray).
    public static let imageEdge = Color(uiColor: UIColor { traits in
        traits.userInterfaceStyle == .dark
            ? UIColor(white: 1, alpha: 0.10)
            : UIColor(white: 0, alpha: 0.08)
    })

    /// Apple neutral elevation ladder.
    public static let ground = adaptive(light: 0xF5F5F7, dark: 0x000000)
    public static let surface = adaptive(light: 0xFFFFFF, dark: 0x1C1C1E)
    public static let elevated = adaptive(light: 0xF2F2F5, dark: 0x2C2C2E)
    public static let primaryInk = adaptive(light: 0x1D1D1F, dark: 0xF5F5F7)
    public static let secondaryInk = adaptive(
        light: 0x5A5A5F,
        dark: 0xA1A1A6,
        highContrastLight: 0x1D1D1F,
        highContrastDark: 0xFFFFFF
    )
}
#endif

// MARK: - Dynamic Type Optical Scale

public enum AppleTypeScale {
    case display, title, section, headline, body, callout, label, caption

    public var font: Font {
        switch self {
        case .display: return .largeTitle.bold()
        case .title: return .title2.bold()
        case .section: return .title3.bold()
        case .headline: return .headline
        case .body: return .body
        case .callout: return .callout
        case .label: return .subheadline
        case .caption: return .footnote
        }
    }

    public var tracking: CGFloat {
        switch self {
        case .display: return -0.4
        case .title: return -0.3
        case .section, .headline: return -0.2
        default: return 0
        }
    }
}

public extension View {
    func appleTypeScale(_ scale: AppleTypeScale) -> some View {
        font(scale.font).tracking(scale.tracking)
    }
}

// MARK: - Tactile Button Styles (44pt+ Hit Targets, 0.96 Press, Reduce Motion Safe)

public struct ApplePrimaryButtonStyle: ButtonStyle {
    public var accent: Color
    public var compact: Bool

    @Environment(\.isEnabled) private var enabled
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.dynamicTypeSize) private var textSize

    public init(accent: Color = .accentColor, compact: Bool = false) {
        self.accent = accent
        self.compact = compact
    }

    public func makeBody(configuration: Configuration) -> some View {
        let shape = RoundedRectangle(cornerRadius: AppleMetrics.radiusControl)
        configuration.label
            .font(.headline)
            .tracking(-0.2)
            .lineLimit(textSize.isAccessibilitySize ? 4 : 2)
            .minimumScaleFactor(0.75)
            .multilineTextAlignment(.center)
            .fixedSize(horizontal: false, vertical: true)
            .padding(.horizontal, compact ? 16 : 20)
            .padding(.vertical, textSize.isAccessibilitySize ? 10 : 6)
            .frame(maxWidth: compact ? nil : .infinity)
            .frame(minHeight: compact ? AppleMetrics.minTarget : AppleMetrics.primaryButtonHeight)
            .foregroundStyle(enabled ? Color.white : Color.secondary)
            .background {
                shape.fill(
                    enabled
                        ? accent.opacity(configuration.isPressed ? 0.86 : 1.0)
                        : Color.secondary.opacity(0.16)
                )
            }
            .contentShape(shape)
            .scaleEffect(configuration.isPressed && enabled && !reduceMotion ? 0.96 : 1.0)
            .animation(
                reduceMotion ? nil : (configuration.isPressed ? AppleMotion.press : AppleMotion.release),
                value: configuration.isPressed
            )
    }
}

public struct AppleSecondaryButtonStyle: ButtonStyle {
    public var fullWidth: Bool

    @Environment(\.isEnabled) private var enabled
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.dynamicTypeSize) private var textSize

    public init(fullWidth: Bool = true) {
        self.fullWidth = fullWidth
    }

    public func makeBody(configuration: Configuration) -> some View {
        let shape = RoundedRectangle(cornerRadius: AppleMetrics.radiusControl)
        configuration.label
            .font(.subheadline.bold())
            .lineLimit(textSize.isAccessibilitySize ? 4 : 2)
            .minimumScaleFactor(0.75)
            .multilineTextAlignment(.center)
            .fixedSize(horizontal: false, vertical: true)
            .padding(.horizontal, 16)
            .padding(.vertical, textSize.isAccessibilitySize ? 10 : 6)
            .frame(maxWidth: fullWidth ? .infinity : nil, minHeight: AppleMetrics.minTarget)
            .foregroundStyle(enabled ? Color.primary : Color.secondary)
            .background(Color.primary.opacity(configuration.isPressed ? 0.08 : 0.04), in: shape)
            .overlay {
                shape.strokeBorder(Color.primary.opacity(0.14), lineWidth: 1)
            }
            .contentShape(shape)
            .scaleEffect(configuration.isPressed && enabled && !reduceMotion ? 0.96 : 1.0)
            .animation(
                reduceMotion ? nil : (configuration.isPressed ? AppleMotion.press : AppleMotion.release),
                value: configuration.isPressed
            )
    }
}

public struct ApplePressableStyle: ButtonStyle {
    public var pressedScale: CGFloat

    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    public init(pressedScale: CGFloat = 0.96) {
        self.pressedScale = max(0.95, pressedScale)
    }

    public func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed && !reduceMotion ? pressedScale : 1.0)
            .opacity(configuration.isPressed && reduceMotion ? 0.72 : 1.0)
            .animation(
                reduceMotion
                    ? AppleMotion.fade
                    : (configuration.isPressed ? AppleMotion.press : AppleMotion.release),
                value: configuration.isPressed
            )
    }
}
