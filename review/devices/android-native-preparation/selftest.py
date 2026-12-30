from pathlib import Path
import xml.etree.ElementTree as ET
import re
root=Path('app/src/main')
ns='{http://schemas.android.com/apk/res/android}'
m=ET.parse(root/'AndroidManifest.xml').getroot()
assert not m.findall('uses-permission')
a=m.find('application')
assert a.get(ns+'allowBackup')=='false'
assert a.get(ns+'usesCleartextTraffic')=='false'
assert a.get(ns+'supportsRtl')=='true'
print('PASS no permissions, cleartext, backup; RTL')
expected={'app_name','heading','lead','preparation','principles'}
for directory in ('values','values-tr','values-ar'):
    items=ET.parse(root/'res'/directory/'strings.xml').getroot()
    assert {x.get('name') for x in items}==expected
    assert all(x.text for x in items)
    print('PASS locale keys', directory)
j=(root/'java/org/islamglobal/preparation/MainActivity.java').read_text()
assert 'android.webkit' not in j and 'android.net' not in j and 'java.net' not in j and 'WebView(' not in j
assert 'TEXT_DIRECTION_LOCALE' in j and 'ScrollView' in j and 'setAccessibilityHeading' in j
assert set(re.findall(r'R\.string\.(\w+)',j))==expected
print('PASS native Activity source, matching resources, locale direction & scroll')
