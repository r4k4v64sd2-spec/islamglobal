import pathlib,json,re
root=pathlib.Path(__file__).resolve().parents[1]
d=json.loads((root/'portfolio/islamglobal-device-coverage.json').read_text())
assert len(d['platforms'])==len({r['id'] for r in d['platforms']})==16
assert all(x['physical']=='not_tested' and x['native']=='not_built' and x['store']=='not_submitted' for x in d['platforms'])
assert {'watchos','wearos','huaweiwatch','androidtv','tvos','ios','android','windows','macos','linux'}<={x['id'] for x in d['platforms']}
assert 'Zero authorized spending' in d['cost_policy']
html=(root/'review/devices/index.html').read_text();js=(root/'review/devices/device.js').read_text()
assert 'noindex,nofollow' in html and "connect-src 'none'" in html
assert not re.search(r'fetch\(|localStorage|sessionStorage|navigator\.geolocation|Notification|sendBeacon|XMLHttpRequest',js)
assert not (root/'site/devices').exists()
print('16 platform classes, all native/physical/store gates open; offline session-only review prototype.')
