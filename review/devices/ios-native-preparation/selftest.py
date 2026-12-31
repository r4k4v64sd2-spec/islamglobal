from pathlib import Path
import plistlib,re
p=plistlib.loads(Path('Info.plist').read_bytes())
assert p['UIDeviceFamily']==[1,2]
assert p['CFBundleSupportedPlatforms']==['iPhoneSimulator']
assert not any(k.startswith('NS') and 'UsageDescription' in k for k in p)
assert 'UIBackgroundModes' not in p and 'NSAppTransportSecurity' not in p
assert p['CFBundleLocalizations']==['en','tr','ar']
print('PASS manifest: iPhone/iPad simulator only, no permission descriptions/background modes')
keys={'heading','lead','preparation','principles'}
for lang in p['CFBundleLocalizations']:
    s=Path(f'Resources/{lang}.lproj/Localizable.strings').read_text()
    found=re.findall(r'^"([^"]+)"\s*=\s*"([^"]+)";$',s,re.M)
    assert len(found)==len(keys) and set(k for k,v in found)==keys
    print('PASS localization keys',lang)
src=Path('Sources/PreparationApp.swift').read_text()
assert set(re.findall(r'Text\("([^"]+)"\)',src))==keys|{'ISLAMGLOBAL'}
assert 'import SwiftUI' in src and 'ScrollView' in src and '.accessibilityAddTraits(.isHeader)' in src
assert not re.search(r'URLSession|URL\(|WebKit|WKWebView|AVAudio|CoreLocation|UserDefaults|Analytics|\bimport\s+(?!SwiftUI)',src)
print('PASS native SwiftUI, scroll, heading accessibility, no network or external framework')

# The preparation target has no app-authored tracking, collection or required-reason API access.
privacy=plistlib.loads(Path('PrivacyInfo.xcprivacy').read_bytes())
assert privacy=={'NSPrivacyTracking':False,'NSPrivacyTrackingDomains':[],'NSPrivacyCollectedDataTypes':[],'NSPrivacyAccessedAPITypes':[]}
assert not re.search(r'UserDefaults|AppStorage|attributesOfItem|creationDate|modificationDate|stat\s*\(|systemUptime|volumeAvailableCapacity|activeInputModes|UIPasteboard|URLSession|Analytics|ATTrackingManager',src)
build=Path('build-simulator.sh').read_text()
assert build.index('cp PrivacyInfo.xcprivacy "$APP/PrivacyInfo.xcprivacy"')<build.index('codesign --force')
assert 'plutil -lint "$APP/PrivacyInfo.xcprivacy"' in build and 'cmp PrivacyInfo.xcprivacy "$APP/PrivacyInfo.xcprivacy"' in build
print('PASS privacy manifest exact no data/track/required-reason claims, bundled before simulator signing; runtime privacy review still pending')
