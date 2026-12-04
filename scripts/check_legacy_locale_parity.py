"""Check the assembled preview, not the source-only CI archive."""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path

LOCALES = Path(__file__).resolve().parents[1] / 'site/locales/navigation.json'
ASSETS = ('manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'brand.webp', 'site-release.json')

class Guide(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang = self.direction = ''
        self.main = self.quran = self.noindex = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'html':
            self.lang = attrs.get('lang', '')
            self.direction = attrs.get('dir', 'ltr')
        if tag == 'main':
            self.main = attrs.get('id') == 'main-content'
        if attrs.get('id') == 'quran-media':
            self.quran = True
        if tag == 'meta' and attrs.get('name', '').lower() == 'robots':
            self.noindex |= 'noindex' in {token.strip() for token in attrs.get('content', '').lower().split(',')}

def problems(root, locales):
    errors = []
    for locale in locales:
        code = locale['code']
        if code in ('tr', 'en'):
            continue
        route = root / 'lang' / (code + '.html')
        try:
            guide = Guide()
            guide.feed(route.read_text(encoding='utf-8'))
            if not (guide.lang == code and guide.direction == locale['direction']
                    and guide.main and guide.quran and guide.noindex):
                errors.append(f'{route.relative_to(root)}: wrong language, direction, guide body, or noindex')
        except (OSError, ValueError):
            errors.append(f'{route.relative_to(root)}: missing or unreadable')
    for asset in ASSETS:
        path = root / asset
        try:
            data = path.read_bytes()
            if asset in ('icon-192.png', 'icon-512.png'):
                size = int(asset[5:-4]).to_bytes(4, 'big')
                valid = data[:8] == b'\x89PNG\r\n\x1a\n' and data[12:24] == b'IHDR' + size * 2
            elif asset == 'brand.webp':
                valid = data[:4] == b'RIFF' and data[8:12] == b'WEBP'
            else:
                obj = json.loads(data)
                valid = isinstance(obj, dict) and bool(obj)
                if asset == 'manifest.webmanifest':
                    icons = obj.get('icons', [])
                    valid = valid and bool(obj.get('name')) and isinstance(icons, list) and {
                        'icon-192.png', 'icon-512.png'
                    }.issubset({
                        icon['src'].removeprefix('/') for icon in icons
                        if isinstance(icon, dict) and isinstance(icon.get('src'), str)
                    })
            if not valid:
                errors.append(f'{asset}: wrong asset identity')
        except (OSError, ValueError, TypeError):
            errors.append(f'{asset}: missing or invalid')
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('preview', type=Path, help='assembled static preview root')
    args = parser.parse_args()
    locales = json.loads(LOCALES.read_text(encoding='utf-8'))['locales']
    errors = problems(args.preview, locales)
    if errors:
        print('\n'.join(errors))
        return 1
    print(f'Legacy locale parity: {len(locales)-2} guides and {len(ASSETS)} assets passed static identity checks.')
    print('Live routing, other public assets and authorized production release are separate checks.')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
