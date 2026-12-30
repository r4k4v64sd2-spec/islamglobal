import SwiftUI

@main
struct PreparationApp: App {
    var body: some Scene {
        WindowGroup { PreparationView() }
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
