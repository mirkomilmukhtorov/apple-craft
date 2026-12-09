import SwiftUI

#if os(macOS)
// MARK: - macOS Native App Scene Starter (NavigationSplitView + Settings + Commands)

public enum AppleMacSection: String, CaseIterable, Identifiable, Hashable {
    case inbox = "Inbox"
    case projects = "Projects"
    case archive = "Archive"

    public var id: String { rawValue }

    public var systemImage: String {
        switch self {
        case .inbox: return "tray"
        case .projects: return "square.grid.2x2"
        case .archive: return "archivebox"
        }
    }
}

public struct AppleMacCommands: Commands {
    public var onNewItem: () -> Void
    public var onQuickOpen: () -> Void

    public init(onNewItem: @escaping () -> Void, onQuickOpen: @escaping () -> Void) {
        self.onNewItem = onNewItem
        self.onQuickOpen = onQuickOpen
    }

    public var body: some Commands {
        CommandGroup(after: .newItem) {
            Button("New Item", action: onNewItem)
                .keyboardShortcut("n", modifiers: .command)

            Button("Quick Open…", action: onQuickOpen)
                .keyboardShortcut("k", modifiers: .command)
        }
    }
}

public struct AppleMacWorkspaceView: View {
    @State private var selection: AppleMacSection? = .inbox
    @State private var searchText = ""

    public init() {}

    public var body: some View {
        NavigationSplitView {
            List(AppleMacSection.allCases, selection: $selection) { section in
                Label(section.rawValue, systemImage: section.systemImage)
                    .tag(section)
            }
            .navigationSplitViewColumnWidth(min: 190, ideal: 220, max: 280)
        } detail: {
            if let section = selection {
                VStack(alignment: .leading, spacing: 16) {
                    Text(section.rawValue)
                        .font(.title2.bold())
                        .foregroundStyle(.primary)
                    Text("Native macOS sidebar, semantic toolbar actions, and standard keyboard shortcuts.")
                        .foregroundStyle(.secondary)
                    Spacer()
                }
                .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
                .padding(24)
                .navigationTitle(section.rawValue)
                .searchable(text: $searchText, prompt: "Search")
                .toolbar {
                    ToolbarItem(placement: .primaryAction) {
                        Button("Add Item", systemImage: "plus") { }
                    }
                }
            } else {
                ContentUnavailableView(
                    "No Section Selected",
                    systemImage: "sidebar.left",
                    description: Text("Choose a section from the sidebar to view its items.")
                )
            }
        }
        .frame(minWidth: 780, minHeight: 520)
    }
}

public struct AppleMacSettingsView: View {
    @AppStorage("appleCraftReduceEffects") private var reduceEffects = false
    @AppStorage("appleCraftCompactDensity") private var compactDensity = false

    public init() {}

    public var body: some View {
        Form {
            Toggle("Reduce translucent effects", isOn: $reduceEffects)
            Toggle("Compact row density", isOn: $compactDensity)
        }
        .formStyle(.grouped)
        .frame(width: 420, height: 180)
    }
}
#endif
