"""SENTETIK ama gecerli dosyalar + kayit paketi uretir. Deterministik."""
import json
import os
import wave
import zipfile
import zlib
from igbook.hashing import file_facts
NL = chr(10)
Q = chr(34)
SQ = chr(39)
AR = {"bcp47": "ar-Arab", "iso639_3": "ara", "script": "Arab", "direction": "rtl"}
TR = {"bcp47": "tr-Latn", "iso639_3": "tur", "script": "Latn", "direction": "ltr"}
DE = {"bcp47": "de-Latn", "iso639_3": "deu", "script": "Latn", "direction": "ltr"}
MODES = ["digital", "download", "print", "listen"]
def mm(v):
    return round(v * 72.0 / 25.4, 3)
def build_pdf(path, pages=2, trim=(150, 220), bleed=3.0, ppi=300, embed=True,
              count_override=None, truncate=False, label="Sentetik"):
    wp, hp = mm(trim[0] + 2 * bleed), mm(trim[1] + 2 * bleed)
    pw, ph = max(1, int(round(wp / 72.0 * ppi))), max(1, int(round(hp / 72.0 * ppi)))
    o = {}
    o[1] = "<< /Type /Catalog /Pages 2 0 R >>"
    o[2] = "<< /Type /Pages /Kids [%s] /Count %d >>" % (
        " ".join("%d 0 R" % (7 + 2 * i) for i in range(pages)),
        pages if count_override is None else count_override)
    if embed:
        o[3] = ("<< /Type /Font /Subtype /TrueType /BaseFont /IGSyntheticSerif "
                "/FontDescriptor 4 0 R >>")
        o[4] = ("<< /Type /FontDescriptor /FontName /IGSyntheticSerif /Flags 32 "
                "/Ascent 750 /Descent -250 /CapHeight 700 /StemV 80 /FontFile2 5 0 R >>")
        fb = zlib.compress(b"IG-SYNTHETIC-FONT-PROGRAM-NOT-A-REAL-FONT" * 8)
        o[5] = ("<< /Length %d /Filter /FlateDecode >>" % len(fb), fb)
    else:
        o[3] = "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    ib = zlib.compress(bytes(pw * ph // 64 + 1), 9)
    o[6] = ("<< /Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace /DeviceGray "
            "/BitsPerComponent 8 /Length %d /Filter /FlateDecode >>" % (pw, ph, len(ib)), ib)
    for i in range(pages):
        pn = 7 + 2 * i
        o[pn] = ("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %s %s] "
                 "/Resources << /Font << /F1 3 0 R >> /XObject << /Im1 6 0 R >> >> "
                 "/Contents %d 0 R >>" % (wp, hp, pn + 1))
        st = ("q %s 0 0 %s 0 0 cm /Im1 Do Q" % (wp, hp) + NL +
              "BT /F1 12 Tf 40 %s Td (%s sayfa %d) Tj ET" % (hp - 60, label, i + 1))
        raw = st.encode("latin-1", "replace")
        o[pn + 1] = ("<< /Length %d >>" % len(raw), raw)
    out = bytearray(b"%PDF-1.7" + bytes([10]))
    off = {}
    for n in sorted(o):
        e = o[n]
        off[n] = len(out)
        out += ("%d 0 obj" % n).encode() + bytes([10])
        if isinstance(e, tuple):
            out += (e[0].encode() + bytes([10]) + b"stream" + bytes([10]) +
                    e[1] + bytes([10]) + b"endstream" + bytes([10]))
        else:
            out += e.encode() + bytes([10])
        out += b"endobj" + bytes([10])
    xref = len(out)
    size = max(o) + 1
    out += ("xref" + NL + "0 %d" % size + NL).encode()
    out += b"0000000000 65535 f " + bytes([10])
    for n in range(1, size):
        out += ("%010d 00000 n " % off.get(n, 0)).encode() + bytes([10])
    out += ("trailer" + NL + "<< /Size %d /Root 1 0 R >>" % size + NL).encode()
    out += ("startxref" + NL + "%d" % xref + NL).encode() + b"%%EOF" + bytes([10])
    blob = bytes(out)
    if truncate:
        blob = blob[:-60]
    with open(path, "wb") as h:
        h.write(blob)
    return {"pages": pages, "px": [pw, ph], "ppi": ppi, "width_pt": wp, "height_pt": hp}
def _xhtml(lang, direction, title, chapters):
    p = ['<?xml version="1.0" encoding="utf-8"?>',
         '<html xmlns=' + Q + 'http://www.w3.org/1999/xhtml' + Q + ' xml:lang=' + Q + lang +
         Q + ' lang=' + Q + lang + Q + ' dir=' + Q + direction + Q + '>',
         '<head><title>' + title + '</title></head><body dir=' + Q + direction + Q + '>']
    for i, (h, b) in enumerate(chapters, 1):
        p.append('<h1 id=' + Q + 'ch%d' % i + Q + '>' + h + '</h1><p>' + b + '</p>')
    p.append('</body></html>')
    return NL.join(p)
def build_epub(path, lang="tr", direction="ltr", title="Sentetik Eser", chapters=None,
               traversal=False, bomb=False, wrong_language=None):
    chapters = chapters or [("Birinci Bolum", "Bu metin sentetik test verisidir."),
                            ("Ikinci Bolum", "Gercek eser metni dagitilmaz.")]
    man = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>']
    refs = []
    for i in range(1, len(chapters) + 1):
        man.append('<item id="ch%d" href="ch%d.xhtml" media-type="application/xhtml+xml"/>' % (i, i))
        refs.append('<itemref idref="ch%d"/>' % i)
    links = "".join('<li><a href="ch%d.xhtml">%s</a></li>' % (i, c[0])
                    for i, c in enumerate(chapters, 1))
    nav = _xhtml(lang, direction, "Icindekiler", []).replace(
        '<body dir=' + Q + direction + Q + '>',
        '<body dir=' + SQ + direction + SQ + '><nav epub:type=' + SQ + 'toc' + SQ +
        ' xmlns:epub=' + SQ + 'http://www.idpf.org/2007/ops' + SQ + '><ol>' + links + '</ol></nav>')
    opf = NL.join([
        '<?xml version="1.0" encoding="utf-8"?>',
        '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bid">',
        '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">',
        '<dc:identifier id="bid">urn:ig:synthetic:' + title.replace(" ", "-") + '</dc:identifier>',
        '<dc:title>' + title + '</dc:title>',
        '<dc:language>' + (wrong_language or lang) + '</dc:language>',
        '<meta property="dcterms:modified">2026-01-01T00:00:00Z</meta>', '</metadata>',
        '<manifest>' + "".join(man) + '</manifest>',
        '<spine page-progression-direction="' + direction + '">' + "".join(refs) + '</spine>',
        '</package>'])
    cont = NL.join([
        '<?xml version="1.0" encoding="utf-8"?>',
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">',
        '<rootfiles><rootfile full-path="OEBPS/content.opf" '
        'media-type="application/oebps-package+xml"/></rootfiles>', '</container>'])
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip",
                   compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", cont, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/content.opf", opf, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav, compress_type=zipfile.ZIP_DEFLATED)
        for i, (h, b) in enumerate(chapters, 1):
            z.writestr("OEBPS/ch%d.xhtml" % i, _xhtml(lang, direction, h, [(h, b)]),
                       compress_type=zipfile.ZIP_DEFLATED)
        if traversal:
            z.writestr("../../evil.txt", "traversal", compress_type=zipfile.ZIP_DEFLATED)
        if bomb:
            z.writestr("OEBPS/huge.bin", bytes(40 << 20), compress_type=zipfile.ZIP_DEFLATED)
    return {"chapters": [c[0] for c in chapters]}
def build_html(path, lang="tr", direction="ltr", with_meta=True):
    head = ['<!DOCTYPE html>']
    if with_meta:
        head += ['<html lang=' + Q + lang + Q + ' dir=' + Q + direction + Q + '>',
                 '<head><meta charset="utf-8"><title>Sentetik Okuma</title></head>']
    else:
        head += ['<html>', '<head><title>Sentetik Okuma</title></head>']
    body = ['<body>',
            '<img alt="Sentetik kapak gorseli" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=">',
            '<h1>Birinci Bolum</h1><p>Bu metin sentetik test verisidir; gercek eser metni degildir.</p>',
            '<h2>Ikinci Bolum</h2><p>Yerel dogrulama icin uretilmistir.</p>', '</body></html>']
    with open(path, "w", encoding="utf-8") as h:
        h.write(NL.join(head + body) + NL)
def build_wav(path, seconds=3.0, rate=8000):
    n = int(seconds * rate)
    with wave.open(path, "wb") as h:
        h.setnchannels(1)
        h.setsampwidth(2)
        h.setframerate(rate)
        h.writeframes(bytes(n * 2))
    return {"duration_ms": int(seconds * 1000)}
def build_mp3(path, frames=100):
    size = int(144 * 128000 / 44100)
    frame = bytes([0xFF, 0xFB, 0x90, 0x00]) + bytes(size - 4)
    with open(path, "wb") as h:
        h.write(frame * frames)
    return {"duration_ms": int(round(frames * 1152 * 1000.0 / 44100))}
def corrupt(path):
    with open(path, "rb") as h:
        b = h.read()
    with open(path, "wb") as h:
        h.write(b"PK" + bytes([3, 4]) + b[4:40] + b"BOZUK-ARSIV")
def right(status="granted", holder="Sentetik Hak Sahibi",
          evidence="local:synthetic/rights/decision.json", scope=None):
    return {"status": status, "holder": holder, "license_id": "LicenseRef-Synthetic",
            "evidence_ref": evidence, "decided_at": "2026-06-01", "expires_at": None,
            "scope": list(scope or MODES), "synthetic": True,
            "notes": "SENTETIK KANIT: gercek telif/ilmî onay degildir."}
def rights(**over):
    base = dict((k, right()) for k in ("redistribution", "translation", "scholarly", "audio"))
    base.update(over)
    return base
def person(i, n, role, native=None):
    d = {"contributor_id": i, "name": n, "role": role}
    if native:
        d["native_language"] = native
    return d
def work(i, title, t, authors, **kw):
    d = {"work_id": i, "title": title, "work_type": t, "original_language": AR,
         "authors": authors, "catalog_only": False, "notes": "Sentetik ornek eser kaydi."}
    d.update(kw)
    return d
def edition(i, wid, stmt, pub, lang, kind, pages=2, **kw):
    d = {"edition_id": i, "work_id": wid, "edition_statement": stmt, "edition_number": 1,
         "publication_year": 2020, "publisher": pub, "language": lang, "content_kind": kind,
         "volumes": [{"volume_id": "V-" + i[2:], "number": 1, "page_count": pages}],
         "archive_id": "AR-" + i[2:],
         "source_url": "https://example.invalid/synthetic/" + i,
         "source_retrieved_at": "2026-06-01", "rights": rights(),
         "notes": "Sentetik edisyon; gercek yayin verisi degildir."}
    if kind in ("translation", "mixed_translation_commentary"):
        d["translators"] = [person("C-TRANSLATOR", "Sentetik Muter cim", "translator", lang["bcp47"])]
    d.update(kw)
    return d
def audio_spec(eid, lang, status="verified", native=None, source=None):
    return {"source_edition_id": source or eid, "source_edition_sha256": None,
            "narrator": "Sentetik Seslendiren", "declared_duration_ms": None,
            "native_review": {"status": status,
                              "reviewer": "Sentetik Ana Dil Uzmani" if status == "verified" else None,
                              "reviewer_native_language": native or lang["bcp47"],
                              "reviewed_at": "2026-07-01" if status == "verified" else None,
                              "report_ref": "local:synthetic/audio-review.json",
                              "synthetic": True}}
def asset(i, eid, mode, fmt, path, lang, root, **kw):
    skip = kw.pop("skip_facts", False)
    mime = {"pdf": "application/pdf", "epub": "application/epub+zip", "html": "text/html",
            "wav": "audio/wav", "mp3": "audio/mpeg"}[fmt]
    d = {"asset_id": i, "edition_id": eid, "volume_id": "V-" + eid[2:], "mode": mode,
         "path": path, "format": fmt, "declared_mime": mime, "declared_sha256": None,
         "declared_bytes": None, "version": "1.0.0", "language": lang, "synthetic": True,
         "notes": "Sentetik test dosyasi."}
    if path and not skip:
        t = os.path.join(root, path)
        if os.path.isfile(t):
            f = file_facts(t)
            d["declared_sha256"] = f["sha256"]
            d["declared_bytes"] = f["bytes"]
    if mode == "print":
        d["print"] = {"trim_mm": [150.0, 220.0], "bleed_mm": 3.0, "binding": "perfect",
                      "page_order": "sequential", "required_ppi": 300,
                      "fonts_embedded_required": True}
        d["declared_page_count"] = 2
        d["native_capture_ppi"] = 400
        d["upscaled"] = False
    if mode == "listen":
        d["audio"] = audio_spec(eid, lang)
    d.update(kw)
    return d
def chapters_audio(n, ms):
    step = ms // n
    return [{"chapter_id": "ch%d" % (i + 1), "title": "Bolum %d" % (i + 1),
             "start_ms": i * step, "end_ms": ms if i == n - 1 else (i + 1) * step,
             "page_start": i + 1, "page_end": i + 1} for i in range(n)]
def build(root):
    inbox = os.path.join(root, "inbox")
    os.makedirs(inbox, exist_ok=True)
    def p(n):
        return os.path.join(inbox, n)
    def rel(n):
        return "inbox/" + n
    build_epub(p("risala_tr.epub"), "tr", "ltr", "Sentetik Risale TR")
    build_epub(p("risala_ar.epub"), "ar", "rtl", "Sentetik Risale AR",
               [("الباب الأول", "نص تجريبي اصطناعي لا يمثل نصا حقيقيا."),
                ("الباب الثاني", "ليس هذا نصا حقيقيا بل بيانات اختبار.")])
    build_epub(p("bukhari_ar.epub"), "ar", "rtl", "Sentetik Buhari AR")
    build_html(p("tefsir_ar.html"), "ar", "rtl")
    build_html(p("risala_tr.html"), "tr", "ltr")
    build_html(p("badmeta.html"), with_meta=False)
    build_pdf(p("print_tr.pdf"), label="Sentetik TR")
    build_pdf(p("print_ar.pdf"), label="Sentetik AR")
    build_pdf(p("lowres.pdf"), ppi=150, label="Lowres")
    build_pdf(p("upscaled.pdf"), ppi=300, label="Upscaled")
    build_pdf(p("nofont.pdf"), embed=False, label="Nofont")
    build_pdf(p("trunc.pdf"), truncate=True, label="Trunc")
    build_pdf(p("count.pdf"), count_override=3, label="Count")
    build_epub(p("trav.epub"), traversal=True, title="Traversal")
    build_epub(p("bomb.epub"), bomb=True, title="Bomb")
    build_epub(p("wronglang.epub"), "tr", "ltr", wrong_language="de", title="WrongLang")
    build_epub(p("dup_shared.epub"), "tr", "ltr", "Sentetik Cakisan Dosya")
    build_epub(p("corrupt.epub"), title="Corrupt")
    corrupt(p("corrupt.epub"))
    wav = build_wav(p("listen_tr.wav"), 3.0)
    wav_ar = build_wav(p("listen_ar.wav"), 4.0)
    build_mp3(p("probe_only.mp3"), 100)
    works = [
        work("W-RISALA", "er-Risale (sentetik)", "reference",
             [person("C-SHAFII", "Sentetik Muellif", "author")], composed_year=820),
        work("W-BUKHARI", "Sahih-i Buhari (sentetik)", "hadith",
             [person("C-BUKHARI", "Sentetik Muhaddis", "author")]),
        work("W-TEFSIR", "Tefsir derlemesi (sentetik)", "tafsir",
             [person("C-MUFESSIR", "Sentetik Mufessir", "author")]),
    ]
    eds = [
        edition("E-RISALA-AR", "W-RISALA", "Sentetik Arapca asil metin", "Sentetik Arsiv", AR, "original_text"),
        edition("E-RISALA-TR", "W-RISALA", "Sentetik Turkce tercume", "Sentetik Yayinevi", TR, "translation"),
        edition("E-RISALA-DE", "W-RISALA", "Sentetik Almanca tercume", "Sentetik Verlag", DE, "translation"),
        edition("E-BUKHARI-AR", "W-BUKHARI", "Sentetik hadis edisyonu", "Sentetik Arsiv", AR, "original_text"),
        edition("E-TEFSIR-AR", "W-TEFSIR", "Sentetik tefsir edisyonu", "Sentetik Arsiv", AR, "commentary"),
        edition("E-ORPHAN", "W-YOK", "Yetim edisyon (eser yok)", "Sentetik", TR, "original_text"),
        edition("E-NOLIC", "W-RISALA", "Lisanssiz tercume", "Sentetik", TR, "translation",
                rights=rights(redistribution=right("missing", None, None))),
        edition("E-FAKELIC", "W-RISALA", "Duzmece lisans", "Sentetik", TR, "translation",
                rights=rights(redistribution=right(evidence=None, holder=None))),
        edition("E-NOTRANS", "W-RISALA", "Tercume izni yok", "Sentetik", TR, "translation",
                rights=rights(translation=right("missing", None, None))),
        edition("E-NOSCHOLAR", "W-RISALA", "Ilmî inceleme yok", "Sentetik", TR, "translation",
                rights=rights(scholarly=right("missing", None, None))),
        edition("E-NOAUDIO", "W-RISALA", "Ses hakki yok", "Sentetik", TR, "translation",
                rights=rights(audio=right("missing", None, None))),
    ]
    A = []
    def add(*a, **k):
        A.append(asset(*a, root=root, **k))
    two = [{"chapter_id": "ch1", "title": "Birinci Bolum"},
           {"chapter_id": "ch2", "title": "Ikinci Bolum"}]
    add("A-TR-DIGITAL", "E-RISALA-TR", "digital", "epub", rel("risala_tr.epub"), TR, chapters=two)
    add("A-TR-DOWNLOAD", "E-RISALA-TR", "download", "epub", rel("risala_tr.epub"), TR)
    add("A-TR-PRINT", "E-RISALA-TR", "print", "pdf", rel("print_tr.pdf"), TR)
    add("A-TR-LISTEN", "E-RISALA-TR", "listen", "wav", rel("listen_tr.wav"), TR,
        chapters=chapters_audio(2, wav["duration_ms"]))
    add("A-TR-HTML", "E-RISALA-TR", "digital", "html", rel("risala_tr.html"), TR, chapters=two)
    add("A-AR-DIGITAL", "E-RISALA-AR", "digital", "epub", rel("risala_ar.epub"), AR, chapters=two)
    add("A-AR-PRINT", "E-RISALA-AR", "print", "pdf", rel("print_ar.pdf"), AR)
    add("A-AR-LISTEN", "E-RISALA-AR", "listen", "wav", rel("listen_ar.wav"), AR,
        chapters=chapters_audio(2, wav_ar["duration_ms"]))
    add("A-BUKHARI-DIGITAL", "E-BUKHARI-AR", "digital", "epub", rel("bukhari_ar.epub"), AR, chapters=two)
    add("A-TEFSIR-DIGITAL", "E-TEFSIR-AR", "digital", "html", rel("tefsir_ar.html"), AR, chapters=two)
    add("A-N-LOWRES", "E-RISALA-TR", "print", "pdf", rel("lowres.pdf"), TR)
    add("A-N-UPSCALE", "E-RISALA-TR", "print", "pdf", rel("upscaled.pdf"), TR,
        native_capture_ppi=150, upscaled=True)
    add("A-N-NOFONT", "E-RISALA-TR", "print", "pdf", rel("nofont.pdf"), TR)
    add("A-N-TRUNC", "E-RISALA-TR", "print", "pdf", rel("trunc.pdf"), TR)
    add("A-N-COUNT", "E-RISALA-TR", "print", "pdf", rel("count.pdf"), TR)
    add("A-N-TRAV", "E-RISALA-TR", "digital", "epub", rel("trav.epub"), TR)
    add("A-N-BOMB", "E-RISALA-TR", "digital", "epub", rel("bomb.epub"), TR)
    add("A-N-WRONGLANG", "E-RISALA-TR", "digital", "epub", rel("wronglang.epub"), TR)
    add("A-N-CORRUPT", "E-RISALA-TR", "digital", "epub", rel("corrupt.epub"), TR)
    add("A-N-MIME", "E-RISALA-TR", "download", "pdf", rel("risala_tr.epub"), TR,
        declared_mime="application/pdf")
    add("A-N-SHA", "E-RISALA-TR", "digital", "epub", rel("risala_tr.epub"), TR,
        declared_sha256="a" * 64)
    add("A-N-SIZE", "E-RISALA-TR", "download", "epub", rel("risala_tr.epub"), TR, declared_bytes=1)
    add("A-N-PATH", "E-RISALA-TR", "digital", "epub", "../evil.epub", TR, skip_facts=True)
    add("A-N-MISSING", "E-RISALA-TR", "digital", "epub", rel("yok.epub"), TR, skip_facts=True)
    add("A-N-CATALOG", "E-RISALA-TR", "digital", "epub", None, TR, catalog_only=True)
    add("A-N-NOLIC", "E-NOLIC", "download", "epub", rel("risala_tr.epub"), TR)
    add("A-N-FAKELIC", "E-FAKELIC", "download", "epub", rel("risala_tr.epub"), TR)
    add("A-N-NOTRANS", "E-NOTRANS", "digital", "epub", rel("risala_tr.epub"), TR)
    add("A-N-NOSCHOLAR", "E-NOSCHOLAR", "digital", "epub", rel("risala_tr.epub"), TR)
    add("A-N-NOAUDIO", "E-NOAUDIO", "listen", "wav", rel("listen_tr.wav"), TR,
        chapters=chapters_audio(2, wav["duration_ms"]))
    add("A-N-NOREVIEW", "E-RISALA-TR", "listen", "wav", rel("listen_tr.wav"), TR,
        chapters=chapters_audio(2, wav["duration_ms"]),
        audio=audio_spec("E-RISALA-TR", TR, "missing"))
    add("A-N-NONNATIVE", "E-RISALA-TR", "listen", "wav", rel("listen_tr.wav"), TR,
        chapters=chapters_audio(2, wav["duration_ms"]),
        audio=audio_spec("E-RISALA-TR", TR, native="en-Latn"))
    add("A-N-AUDIOED", "E-RISALA-TR", "listen", "wav", rel("listen_tr.wav"), TR,
        chapters=chapters_audio(2, wav["duration_ms"]),
        audio=audio_spec("E-RISALA-TR", TR, source="E-RISALA-AR"))
    add("A-N-AUDIOIDX", "E-RISALA-TR", "listen", "wav", rel("listen_tr.wav"), TR,
        chapters=[{"chapter_id": "ch1", "title": "Bolum 1", "start_ms": 0, "end_ms": 1000},
                  {"chapter_id": "ch2", "title": "Bolum 2", "start_ms": 900, "end_ms": 5000}])
    add("A-N-DUP-TR", "E-RISALA-TR", "digital", "epub", rel("dup_shared.epub"), TR)
    add("A-N-DUP-DE", "E-RISALA-DE", "digital", "epub", rel("dup_shared.epub"), DE)
    add("A-N-HTMLMETA", "E-RISALA-TR", "digital", "html", rel("badmeta.html"), TR)
    add("A-N-WORKMISSING", "E-ORPHAN", "digital", "epub", rel("risala_tr.epub"), TR)
    add("A-N-PRINT-NONPDF", "E-RISALA-TR", "print", "epub", rel("risala_tr.epub"), TR)
    add("A-N-LISTEN-NOTAUDIO", "E-RISALA-TR", "listen", "epub", rel("risala_tr.epub"), TR)
    text_sha = {}
    for a in A:
        if a["mode"] == "digital" and a.get("path"):
            t = os.path.join(root, a["path"])
            if os.path.isfile(t):
                text_sha.setdefault(a["edition_id"], file_facts(t)["sha256"])
    dur = {"listen_tr.wav": wav["duration_ms"], "listen_ar.wav": wav_ar["duration_ms"]}
    for a in A:
        if a["mode"] == "listen" and a.get("audio"):
            if a["audio"]["source_edition_sha256"] is None:
                a["audio"]["source_edition_sha256"] = text_sha.get(a["edition_id"])
            if a["audio"]["declared_duration_ms"] is None and a.get("path"):
                a["audio"]["declared_duration_ms"] = dur.get(os.path.basename(a["path"]))
    return {"schema_version": "ig-book-schema-1.0.0",
            "synthetic_notice": "Tum veriler sentetiktir; gercek metin/onay icermez.",
            "works": works, "editions": eds, "assets": A}
def write_bundle(root, path=None):
    b = build(root)
    t = path or os.path.join(root, "data", "synthetic_bundle.json")
    os.makedirs(os.path.dirname(t), exist_ok=True)
    with open(t, "w", encoding="utf-8") as h:
        h.write(json.dumps(b, ensure_ascii=False, indent=2) + chr(10))
    return t, b
def write_fixture_registry(root, count=3):
    langs = [
        {"project_language_id": "ig-lang-tur", "bcp47": "tr-Latn", "iso639_3": "tur",
         "script": "Latn", "direction": "ltr"},
        {"project_language_id": "ig-lang-ara", "bcp47": "ar-Arab", "iso639_3": "ara",
         "script": "Arab", "direction": "rtl"},
        {"project_language_id": "ig-lang-deu", "bcp47": "de-Latn", "iso639_3": "deu",
         "script": "Latn", "direction": "ltr"},
    ][:count]
    doc = {"source": "TEST FIXTURE - kanonik proje dil kaydi DEGILDIR", "fixture": True,
           "not_a_real_language_list": True, "languages": langs}
    t = os.path.join(root, "data", "language_registry.fixture.json")
    os.makedirs(os.path.dirname(t), exist_ok=True)
    with open(t, "w", encoding="utf-8") as h:
        h.write(json.dumps(doc, ensure_ascii=False, indent=2) + chr(10))
    return t
