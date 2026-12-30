# ISLAMGLOBAL iOS/iPadOS native preparation review

Exact source holding-page snapshot: 9b112ccda59a4abfd21681e2a2251b17d9332d1a309fbf03b709ea6d31ca791b. Only approved TR/EN/AR holding wording; all other locales fall back to English. The 181 languages figure is a project goal, not a translated count. No religious content, network, tracking, permissions, account, paid dependency, or personal data.

Native SwiftUI text, scroll, dynamic type, system colors and headings. Build via installed Xcode toolchain `./build-simulator.sh`; simulator-only bundle signed ad hoc with no Apple account or release certificate. No App Store IPA, physical install or store submission. Local static checks: `python3 selftest.py`. A public-repository standard macOS hosted runner can compile the app if the existing iOS SDK is present; no download/license acceptance is attempted.

Sources: https://docs.github.com/en/actions/reference/runners/github-hosted-runners (standard public runners free) and https://github.com/actions/runner-images/blob/main/images/macos/macos-15-arm64-Readme.md (runner Xcode/SDK inventory). Exact runner tool versions are recorded during CI. Not a watchOS/tvOS/macOS app and not an assertion of feature parity. Physical iPhone/iPad VoiceOver, orientation, font sizing and install tests remain open.
