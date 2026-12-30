# ISLAMGLOBAL desktop native preparation (review only)

Holding page exact source revision 8e986a84ad8840eb9d32f36c6f9c3d263f63c9176ba1d4c2efdfab76b3c308b4. Existing TR/EN/AR wording only; English fallback for other languages. Goal of 181 is not a translation count. No network, ads, tracking, personal data or religious content.

macOS: native SwiftUI .app, built offline with installed Xcode SDK, ad hoc local signature, native executable locale self-test (non-GUI). Windows: WPF net8.0-windows portable framework-dependent x64 runner apphost EXE + DLL and runtime metadata; installed .NET Desktop Runtime 8 required on actual device. No remote packages (NuGet sources cleared), installer, elevation, Authenticode or store. Windows native executable locale self-test (non-GUI). Neither target is a physical-device or UI smoke test, notarized, installed or published.

Run `python3 selftest.py` in candidate root for static source checks. Actual builds on respective OS only. Standard public GitHub runners cost-free per https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax ; Windows runner inventory https://github.com/actions/runner-images/blob/main/images/windows/Windows2025-Readme.md ; macOS runner inventory https://github.com/actions/runner-images/blob/main/images/macos/macos-15-arm64-Readme.md. No account enrollment/terms acceptance/SDK installation.
