"""Check the assembled preview, not the source-only CI archive."""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path

LOCALES = Path(__file__).resolve().parents[1] / 'site/locales/navigation.json'
ASSETS = ('manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'brand.webp', 'site-release.json')

# Describes review status only; never adds religious claims or changes guide bodies.
REVIEW_DESCRIPTIONS = {
    "am": "የ ISLAMGLOBAL የማጣቀሻ መመሪያ ረቂቅ። የይዘትና የምንጭ ግምገማ ገና አልተጠናቀቀም።",
    "ar": "مسودة دليل ISLAMGLOBAL باللغة العربية. لا تزال مراجعة المحتوى والمصادر قيد الانتظار.",
    "bn": "ISLAMGLOBAL-এর বাংলা খসড়া তথ্যনির্দেশিকা। বিষয়বস্তু ও উৎসের পর্যালোচনা এখনো সম্পন্ন হয়নি।",
    "de": "Deutschsprachiger Referenzleitfaden von ISLAMGLOBAL im Entwurf. Die Prüfung der Inhalte und Quellen steht noch aus.",
    "es": "Guía de referencia de ISLAMGLOBAL en español, en borrador. La revisión del contenido y de las fuentes está pendiente.",
    "fa": "پیش‌نویس راهنمای مرجع ISLAMGLOBAL به فارسی. بررسی محتوا و منابع هنوز تکمیل نشده است.",
    "fil": "Burador ng gabay na sanggunian ng ISLAMGLOBAL sa Filipino. Hindi pa tapos ang pagsusuri ng nilalaman at mga sanggunian.",
    "fr": "Guide de référence ISLAMGLOBAL en français, à l’état de brouillon. La vérification du contenu et des sources reste à effectuer.",
    "ha": "Daftarin jagorar ISLAMGLOBAL a Hausa. Har yanzu ba a kammala nazarin abubuwan ciki da tushensu ba.",
    "hi": "ISLAMGLOBAL की हिंदी संदर्भ मार्गदर्शिका का प्रारूप। सामग्री और स्रोतों की समीक्षा अभी पूरी नहीं हुई है।",
    "id": "Draf panduan referensi ISLAMGLOBAL dalam bahasa Indonesia. Peninjauan isi dan sumber belum selesai.",
    "it": "Bozza della guida di riferimento ISLAMGLOBAL in italiano. La revisione dei contenuti e delle fonti è ancora da completare.",
    "ja": "ISLAMGLOBALの日本語参考ガイド（草稿）です。内容と出典の確認はまだ完了していません。",
    "ko": "ISLAMGLOBAL 한국어 참고 안내서 초안입니다. 내용과 출처에 대한 검토는 아직 완료되지 않았습니다.",
    "ms": "Draf panduan rujukan ISLAMGLOBAL dalam bahasa Melayu. Semakan kandungan dan sumber belum selesai.",
    "nl": "Nederlandstalige conceptversie van de ISLAMGLOBAL-referentiegids. De inhoud en bronnen moeten nog worden beoordeeld.",
    "pa": "ISLAMGLOBAL ਦੀ ਪੰਜਾਬੀ ਹਵਾਲਾ ਗਾਈਡ ਦਾ ਖਰੜਾ। ਸਮੱਗਰੀ ਅਤੇ ਸਰੋਤਾਂ ਦੀ ਸਮੀਖਿਆ ਅਜੇ ਪੂਰੀ ਨਹੀਂ ਹੋਈ।",
    "pl": "Robocza wersja polskiego przewodnika informacyjnego ISLAMGLOBAL. Weryfikacja treści i źródeł nie została jeszcze zakończona.",
    "pt": "Rascunho do guia de referência ISLAMGLOBAL em português. A revisão do conteúdo e das fontes ainda está pendente.",
    "ru": "Черновик справочного руководства ISLAMGLOBAL на русском языке. Проверка содержания и источников ещё не завершена.",
    "so": "Qabyo-qoraalka hagaha tixraaca ISLAMGLOBAL ee Af-Soomaaliga. Dib-u-eegista nuxurka iyo ilaha weli lama dhammaystirin.",
    "sw": "Rasimu ya mwongozo wa marejeo wa ISLAMGLOBAL kwa Kiswahili. Uhakiki wa maudhui na vyanzo bado haujakamilika.",
    "ta": "ISLAMGLOBAL தமிழ் மேற்கோள் வழிகாட்டியின் வரைவு. உள்ளடக்கம் மற்றும் ஆதாரங்களின் மதிப்பாய்வு இன்னும் நிறைவடையவில்லை.",
    "te": "ISLAMGLOBAL తెలుగు సూచన మార్గదర్శిని ముసాయిదా. విషయవస్తువు, మూలాధారాల సమీక్ష ఇంకా పూర్తికాలేదు.",
    "th": "ร่างคู่มืออ้างอิง ISLAMGLOBAL ภาษาไทย การตรวจสอบเนื้อหาและแหล่งอ้างอิงยังไม่เสร็จสิ้น",
    "uk": "Чернетка довідкового посібника ISLAMGLOBAL українською мовою. Перевірку змісту та джерел ще не завершено.",
    "ur": "ISLAMGLOBAL کی اردو حوالہ جاتی رہنما کا مسودہ۔ مواد اور مآخذ کا جائزہ ابھی مکمل نہیں ہوا۔",
    "uz": "ISLAMGLOBAL o‘zbekcha ma’lumotnoma qo‘llanmasining qoralamasi. Mazmun va manbalarni tekshirish hali yakunlanmagan.",
    "vi": "Bản dự thảo hướng dẫn tham khảo ISLAMGLOBAL bằng tiếng Việt. Việc rà soát nội dung và nguồn vẫn chưa hoàn tất.",
    "zh-Hans": "ISLAMGLOBAL 简体中文参考指南草稿。内容与来源的审核尚未完成。",
    "zh-Hant": "ISLAMGLOBAL 繁體中文參考指南草稿。內容與來源的審查尚未完成。"
}

# Navigation labels only; translation review remains required before publication.
REVIEW_LINK_LABELS = {
    "am": "የመመሪያ ረቂቅ",
    "ar": "مسودة الدليل",
    "bn": "খসড়া নির্দেশিকা",
    "de": "Leitfaden (Entwurf)",
    "es": "Guía (borrador)",
    "fa": "پیش‌نویس راهنما",
    "fil": "Burador ng gabay",
    "fr": "Guide (brouillon)",
    "ha": "Daftarin jagora",
    "hi": "मार्गदर्शिका (प्रारूप)",
    "id": "Draf panduan",
    "it": "Guida (bozza)",
    "ja": "ガイド（草稿）",
    "ko": "안내서 초안",
    "ms": "Draf panduan",
    "nl": "Conceptgids",
    "pa": "ਗਾਈਡ ਦਾ ਖਰੜਾ",
    "pl": "Przewodnik (wersja robocza)",
    "pt": "Guia (rascunho)",
    "ru": "Черновик руководства",
    "so": "Qabyo-qoraalka hagaha",
    "sw": "Rasimu ya mwongozo",
    "ta": "வழிகாட்டி வரைவு",
    "te": "మార్గదర్శిని ముసాయిదా",
    "th": "ร่างคู่มือ",
    "uk": "Чернетка посібника",
    "ur": "رہنما کا مسودہ",
    "uz": "Qo‘llanma qoralamasi",
    "vi": "Bản dự thảo hướng dẫn",
    "zh-Hans": "指南草稿",
    "zh-Hant": "指南草稿"
}
RTL_GUIDES = frozenset(('ar', 'fa', 'ur'))

def review_link_direction(code):
    if code not in REVIEW_LINK_LABELS:
        raise ValueError('Unknown guide locale: ' + code)
    return 'rtl' if code in RTL_GUIDES else 'ltr'

class DescriptionHead(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_head = False
        self.heads = 0
        self.descriptions = []

    def handle_starttag(self, tag, attrs):
        if tag == 'head':
            self.heads += 1
            self.in_head = True
        if tag == 'meta' and dict(attrs).get('name', '').lower() == 'description':
            self.descriptions.append((self.in_head, dict(attrs).get('content') or ''))

    def handle_endtag(self, tag):
        if tag == 'head':
            self.in_head = False

def review_description_html(html, code):
    """Insert one locale-specific description into an isolated review guide."""
    from html import escape
    import re
    if code not in REVIEW_DESCRIPTIONS:
        raise ValueError('Unknown guide locale: ' + code)
    head = DescriptionHead()
    head.feed(html)
    head.close()
    if head.heads != 1 or len(re.findall(r'</head\s*>', html, re.I)) != 1:
        raise ValueError('Invalid guide head: ' + code)
    if head.descriptions:
        if head.descriptions == [(True, REVIEW_DESCRIPTIONS[code])]:
            return html
        # Never silently overwrite unexpected archived metadata.
        raise ValueError('Unexpected existing guide description: ' + code)
    tag = '<meta name="description" content="' + escape(REVIEW_DESCRIPTIONS[code], quote=True) + '">'
    return re.sub(r'</head\s*>', lambda m: tag + m.group(), html, count=1, flags=re.I)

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
            html = route.read_text(encoding='utf-8')
            guide.feed(html)
            head = DescriptionHead()
            head.feed(html)
            head.close()
            if head.heads != 1 or head.descriptions != [(True, REVIEW_DESCRIPTIONS.get(code))]:
                errors.append(f'{route.relative_to(root)}: missing, duplicate or incorrect review description')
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


def index_routes(locales):
    routes = {item['code']: ('/kuran' if item['code'] == 'tr' else '/kuran-' + item['code'])
              for item in locales}
    if len(routes) != 33 or len(locales) != 33:
        raise ValueError('Expected exactly 33 registered locale routes')
    return routes


def index_identity_errors(html, locale, routes, source):
    """Reject fallback, missing records, incorrect links or language on assembled index HTML."""
    import re
    class Index(HTMLParser):
        def __init__(self):
            super().__init__()
            self.root = {}
            self.links = []
            self.main = {}
            self.noindex = False
        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if tag == 'html': self.root = a
            if tag == 'main': self.main = a
            if tag == 'a' and 'lang' in a: self.links.append(a)
            if tag == 'meta' and a.get('name', '').lower() == 'robots':
                self.noindex |= 'noindex' in {x.strip() for x in a.get('content', '').lower().split(',')}
    parser = Index()
    parser.feed(html)
    parser.close()
    code = locale['code']
    route = routes[code]
    errors = []
    if parser.root.get('lang') != code or parser.root.get('dir', 'ltr') != locale['direction']:
        errors.append(route + ': incorrect language or direction')
    if (len(parser.links) != len(routes) or
            {a['lang']: a.get('href') for a in parser.links} != routes or
            [a['lang'] for a in parser.links if a.get('aria-current') == 'page'] != [code]):
        errors.append(route + ': incorrect locale selector')
    if not parser.noindex or parser.main.get('id') != 'main' or parser.main.get('tabindex') != '-1':
        errors.append(route + ': missing review protection or main target')
    rows = re.findall(r'<article class="card" data-filter=""><span class="num">(\d{3}) · (\d+) [^<]+</span><h3(?: lang="tr" dir="ltr")?>([^<]+)</h3><a href="(https://quran\.com/\d+)">[^<]+</a></article>', html)
    if (len(rows) != 114 or sum(int(v) for _, v, _, _ in rows) != 6236 or
            [(int(n), int(v), name, url) for n, v, name, url in rows] !=
            [(x['number'], x['verses'], x['name'], x['url']) for x in source]):
        errors.append(route + ': incorrect source rows')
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
            self.current = None
        def handle_starttag(self, tag, attrs):
            if tag == "a":
                self.current = (dict(attrs), [])
        def handle_data(self, data):
            if self.current is not None:
                self.current[1].append(data)
        def handle_endtag(self, tag):
            if tag == "a" and self.current is not None:
                attrs, chunks = self.current
                self.links.append((attrs, ''.join(chunks)))
                self.current = None

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(root)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    origin = "http://127.0.0.1:" + str(server.server_port)
    codes = [x["code"] for x in locales if x["code"] not in ("tr", "en")]
    errors = []
    try:
        routes = index_routes(locales)
        source = json.loads((Path(__file__).resolve().parents[1] / 'site/kuran.json').read_text(encoding='utf-8'))
        for locale in locales:
            route = routes[locale['code']]
            try:
                with urlopen(origin + route, timeout=5) as response:
                    data = response.read()
                    if (response.status != 200 or response.geturl() != origin + route
                            or response.headers.get_content_type() != "text/html"
                            or data != (root / (route[1:] + '.html')).read_bytes()):
                        errors.append(route + ": unexpected HTTP identity or content")
                    errors.extend(index_identity_errors(data.decode('utf-8'), locale, routes, source))
            except (OSError, URLError, ValueError) as exc:
                errors.append(route + ": " + str(exc))
        with urlopen(origin + "/languages", timeout=5) as response:
            directory = DirectoryLinks()
            directory.feed(response.read().decode("utf-8"))
            links = [(attrs, label) for attrs, label in directory.links
                     if attrs.get("href", "").startswith("/lang/")]
            if sorted(attrs["href"] for attrs, _ in links) != sorted("/lang/" + code for code in codes):
                errors.append("Language directory: missing, extra or duplicate guide links")
            for attrs, label in links:
                code = attrs["href"].split("/")[-1]
                if (code not in REVIEW_LINK_LABELS or attrs.get("lang") != code
                        or attrs.get("dir") != review_link_direction(code)
                        or label != REVIEW_LINK_LABELS[code]):
                    errors.append("Language directory: incorrect guide label or direction: " + code)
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
            print(f'Loopback HTTP: {len(locales)} index routes, {len(locales)-2} guide routes, {len(ASSETS)} asset routes and language directory passed.')
    if errors:
        print('\n'.join(errors))
        return 1
    print(f'Legacy locale parity: {len(locales)-2} guides and {len(ASSETS)} assets passed static identity checks.')
    print('Live routing, other public assets and authorized production release are separate checks.')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
