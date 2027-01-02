import SwiftUI
import Foundation
import Darwin

struct PreparationApp: App {
    var body: some Scene {
        WindowGroup { PreparationView().frame(minWidth: 340, minHeight: 280) }
    }
}

struct PreparationView: View {
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 22) {
                Text("ISLAMGLOBAL")
                    .font(.headline)
                    .accessibilityAddTraits(.isHeader)
                Text("heading")
                    .font(.largeTitle.bold())
                    .accessibilityAddTraits(.isHeader)
                Text("lead")
                    .font(.body)
                Text("preparation")
                    .font(.headline)
                Text("principles")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
            .frame(maxWidth: 680, alignment: .leading)
            .padding(24)
            .frame(maxWidth: .infinity, alignment: .center)
        }
        .accessibilityIdentifier("preparation-screen")
    }
}

@main
@MainActor
struct Entry {
    static func main() {
        if CommandLine.arguments.contains("--self-test") {
            let keys = ["heading", "lead", "preparation", "principles"]
            for lang in ["en", "tr", "ar"] {
                guard let path = Bundle.main.path(forResource: lang, ofType: "lproj"), let bundle = Bundle(path: path) else { exit(1) }
                for key in keys { if bundle.localizedString(forKey: key, value: nil, table: nil) == key { exit(1) } }
            }
            print("PASS macOS native executable localization self-test")
            return
        }
        PreparationApp.main()
    }
}
