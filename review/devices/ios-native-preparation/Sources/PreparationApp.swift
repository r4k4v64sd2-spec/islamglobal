import SwiftUI

@main
struct PreparationApp: App {
    var body: some Scene {
        WindowGroup { PreparationView() }
    }
}

struct PreparationView: View {
    @Environment(\.colorSchemeContrast) private var contrast
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 22) {
                Text("ISLAMGLOBAL")
                    .fixedSize(horizontal: false, vertical: true)
                    .font(.headline)
                    .accessibilityAddTraits(.isHeader)
                Text("heading")
                    .fixedSize(horizontal: false, vertical: true)
                    .font(.largeTitle.bold())
                    .accessibilityAddTraits(.isHeader)
                Text("lead")
                    .fixedSize(horizontal: false, vertical: true)
                    .font(.body)
                Text("preparation")
                    .fixedSize(horizontal: false, vertical: true)
                    .font(.headline)
                Text("principles")
                    .fixedSize(horizontal: false, vertical: true)
                    .font(.footnote)
                    .foregroundStyle(contrast == .increased ? Color.primary : Color.secondary)
            }
            .frame(maxWidth: 680, alignment: .leading)
            .padding(24)
            .frame(maxWidth: .infinity, alignment: .center)
        }
        .accessibilityIdentifier("preparation-screen")
    }
}
