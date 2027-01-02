"""Offline navigation contract for both full and holding release roots.
External links and JS-generated states need separate live/browser checks.
"""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
import unittest
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://offline.invalid'

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.ids = Counter()
        self.links = []
        self.feed(path.read_text(encoding='utf-8'))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'):
            self.ids[a['id']] += 1
        if tag in ('a', 'area') and 'href' in a:
            self.links.append((a['href'], self.getpos()[0]))

def audit(root):
    root = root.resolve()
    pages = {p.resolve(): Page(p) for p in root.rglob('*.html')}
    failures = []
    internal = external = 0
    for p, page in pages.items():
        rel = p.relative_to(root).as_posix()
        for name, count in page.ids.items():
            if count > 1:
                failures.append((rel, 0, name, 'duplicate id'))
        for href, line in page.links:
            def fail(reason):
                failures.append((rel, line, href, reason))
            try:
                raw = urlsplit(href)
                if raw.scheme or raw.netloc:
                    external += 1
                    continue
                internal += 1
                if '\\' in href or any(ord(c) < 32 for c in href):
                    fail('unsafe path')
                    continue
                u = urlsplit(urljoin(ORIGIN + '/' + rel, href))
                q = (root / unquote(u.path).lstrip('/')).resolve()
                if q != root and root not in q.parents:
                    fail('path escaped release root')
                    continue
                options = [q, q / 'index.html']
                if not q.suffix:
                    options.append(q.with_suffix('.html'))
                target = next((x.resolve() for x in options if x.is_file()), None)
                if target is None:
                    fail('missing route or download')
                    continue
                if root not in target.parents:
                    fail('target escaped release root')
                    continue
                anchor = unquote(u.fragment).split(':~:text=', 1)[0]
                if anchor and target in pages and pages[target].ids[anchor] != 1:
                    fail('missing or ambiguous fragment')
            except (ValueError, OSError) as exc:
                fail('invalid URL or path: ' + str(exc))
    return len(pages), internal, external, failures

class Regression(unittest.TestCase):
    def test_navigation(self):
        with TemporaryDirectory() as directory:
            r = Path(directory)
            (r/'index.html').write_text('<a href="/lesson#one">x</a><a href="/lesson.html#%C3%A7">x</a><a href="/#top">x</a><a href="/docs/data.csv" download>x</a><a href="https://example.org/else">x</a><p id="top"></p>')
            (r/'lesson.html').write_text('<p id="one"></p><p id="ç"></p>')
            (r/'docs').mkdir()
            (r/'docs/data.csv').write_text('a,b')
            self.assertEqual(audit(r), (2, 4, 1, []))
            for html, reason in [
                ('<a href="/missing">x</a>', 'missing route or download'),
                ('<a href="/lesson#absent">x</a>', 'missing or ambiguous fragment'),
                ('<a href="/docs/missing.csv" download>x</a>', 'missing route or download'),
                ('<p id="same"></p><p id="same"></p>', 'duplicate id'),
                ('<a href="/lesson#one:~:text=word">x</a>', None),
                ('<a href="/%2e%2e/outside">x</a>', 'path escaped release root'),
            ]:
                with self.subTest(html=html):
                    (r/'index.html').write_text(html)
                    failures = audit(r)[-1]
                    self.assertEqual([f[-1] for f in failures], [reason] if reason else [])

if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Regression)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
    for path in (ROOT/'site', ROOT/'deploy/holding-20261230'):
        pages, internal, external, issues = audit(path)
        for issue in issues:
            print(path.name, *issue)
        print(f'{path.name}: {pages} HTML; {internal} internal links; {external} external links excluded; {len(issues)} issues')
        if issues:
            raise SystemExit(1)
