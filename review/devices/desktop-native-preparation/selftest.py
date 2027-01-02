from pathlib import Path
import json,plistlib,re,xml.etree.ElementTree as ET
m=plistlib.loads(Path('macos/Info.plist').read_bytes())
assert m['CFBundlePackageType']=='APPL' and m['CFBundleLocalizations']==['en','tr','ar'] and not any('UsageDescription' in k for k in m)
data=json.loads(Path('windows/Holding.json').read_text(encoding='utf-8'))
assert set(data)=={'en','tr','ar'}
for lang in data:
 s=Path(f'macos/Resources/{lang}.lproj/Localizable.strings').read_text(encoding='utf-8')
 assert dict(re.findall(r'^"([^"]+)"\s*=\s*"([^"]+)";$',s,re.M))==data[lang]
 assert set(data[lang])=={'heading','lead','preparation','principles'}
 print('PASS approved shared locale keys',lang)
p=ET.parse('windows/Preparation.csproj').getroot()
assert p.find('.//TargetFramework').text=='net8.0-windows'
assert p.find('.//UseWPF').text=='true' and not p.findall('.//PackageReference')
assert ET.parse('windows/NuGet.Config').find('.//clear') is not None
assert ET.parse('windows/app.manifest').find('.//{urn:schemas-microsoft-com:asm.v3}requestedExecutionLevel').get('level')=='asInvoker'
print('PASS WPF framework, no remote packages, no elevation')
for path in ['macos/PreparationApp.swift','windows/Program.cs']:
 t=Path(path).read_text(encoding='utf-8')
 assert 'Scroll' in t and ('accessib' in t.lower() or 'Automation' in t)
 assert not re.search(r'URLSession|HttpClient|WebKit|WebView|Analytics|CoreLocation|System\.Net',t)
 assert '--self-test' in t
 print('PASS native source',path)
