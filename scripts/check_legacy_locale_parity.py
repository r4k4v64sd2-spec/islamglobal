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


def check_http(root, locales):
    """Exercise extensionless guide URLs over loopback, never a production deployment."""
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    from threading import Thread
    from urllib.request import urlopen
    from urllib.error import URLError

    class Handler(SimpleHTTPRequestHandler):
        def translate_path(self, path):
            target = Path(super().translate_path(path))
            if not target.exists() and target.with_suffix(".html").is_file():
                return str(target.with_suffix(".html"))
            return str(target)

        def log_message(self, *_):
            pass

    class DirectoryLinks(HTMLParser):
        def __init__(self):
            super().__init__()
            self.links = []
        def handle_starttag(self, tag, attrs):
            if tag == "a":
                self.links.append(dict(attrs).get("href", ""))

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(root)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    origin = "http://127.0.0.1:" + str(server.server_port)
    codes = [x["code"] for x in locales if x["code"] not in ("tr", "en")]
    errors = []
    try:
        with urlopen(origin + "/languages", timeout=5) as response:
            directory = DirectoryLinks()
            directory.feed(response.read().decode("utf-8"))
            links = [x for x in directory.links if x.startswith("/lang/")]
            if sorted(links) != sorted("/lang/" + code for code in codes):
                errors.append("Language directory: missing, extra or duplicate guide links")
        for code in codes:
            route = "/lang/" + code
            try:
                with urlopen(origin + route, timeout=5) as response:
                    data = response.read()
                    if (response.status != 200 or response.geturl() != origin + route
                            or response.headers.get_content_type() != "text/html"
                            or data != (root / "lang" / (code + ".html")).read_bytes()):
                        errors.append(route + ": unexpected HTTP identity or content")
            except (OSError, URLError, ValueError) as exc:
                errors.append(route + ": " + str(exc))
        for asset in ASSETS:
            try:
                with urlopen(origin + "/" + asset, timeout=5) as response:
                    if (response.status != 200 or response.geturl() != origin + "/" + asset
                            or response.headers.get_content_type() == "text/html"
                            or response.read() != (root / asset).read_bytes()):
                        errors.append(asset + ": unexpected HTTP identity or content")
            except (OSError, URLError, ValueError) as exc:
                errors.append(asset + ": " + str(exc))
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('preview', type=Path, help='assembled static preview root')
    parser.add_argument('--http', action='store_true', help='also verify assembled links and exact bytes over loopback HTTP')
    args = parser.parse_args()
    locales = json.loads(LOCALES.read_text(encoding='utf-8'))['locales']
    errors = problems(args.preview, locales)
    if args.http and not errors:
        errors.extend(check_http(args.preview, locales))
        if not errors:
            print(f'Loopback HTTP: {len(locales)-2} guide routes, {len(ASSETS)} asset routes and language directory passed.')
    if errors:
        print('\n'.join(errors))
        return 1
    print(f'Legacy locale parity: {len(locales)-2} guides and {len(ASSETS)} assets passed static identity checks.')
    print('Live routing, other public assets and authorized production release are separate checks.')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
