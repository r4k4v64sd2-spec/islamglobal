"""Bicim tanima + PDF/EPUB/HTML/ses yapi sondalari (bagimliliksiz)."""
import posixpath
import re
import unicodedata
import wave
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser
from .safepath import check_zip_member, zip_bomb_reasons
MIME_BY_FORMAT = {"pdf": "application/pdf", "epub": "application/epub+zip",
                  "html": "text/html", "wav": "audio/wav", "mp3": "audio/mpeg"}
BS = chr(92)
WS = BS + "s*"
NUM = "(-?[0-9]+(?:[.][0-9]+)?)"
OBJ = re.compile(("([0-9]+)" + BS + "s+([0-9]+)" + BS + "s+obj").encode())
MEDIABOX = re.compile(("/MediaBox" + WS + BS + "[" + WS + NUM + WS + NUM + WS + NUM + WS + NUM).encode())
COUNT = re.compile(("/Count" + WS + "([0-9]+)").encode())
BASEFONT = re.compile(("/BaseFont" + WS + "/([A-Za-z0-9+,_-]+)").encode())
CONTENTS = re.compile(("/Contents" + WS + "([0-9]+)" + WS + "[0-9]+" + WS + "R").encode())
FONTDESC = re.compile(("/FontDescriptor" + WS + "([0-9]+)" + WS + "[0-9]+" + WS + "R").encode())
WIDTH = re.compile(("/Width" + WS + "([0-9]+)").encode())
HEIGHT = re.compile(("/Height" + WS + "([0-9]+)").encode())
XOBJ = re.compile(("/([A-Za-z0-9]+)" + WS + "([0-9]+)" + WS + "[0-9]+" + WS + "R").encode())
CMDO = re.compile((NUM + WS + NUM + WS + NUM + WS + NUM + WS + NUM + WS + NUM + WS +
                   "cm" + WS + "/([A-Za-z0-9]+)" + WS + "Do").encode())
NS = {"opf": "http://www.idpf.org/2007/opf", "dc": "http://purl.org/dc/elements/1.1/",
      "cnt": "urn:oasis:names:tc:opendocument:xmlns:container",
      "xhtml": "http://www.w3.org/1999/xhtml"}
def sniff(path):
    with open(path, "rb") as h:
        head = h.read(4096)
    if head.startswith(b"%PDF-"):
        return "pdf", "application/pdf"
    if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
        return "wav", "audio/wav"
    if head.startswith(b"ID3") or (len(head) > 1 and head[0] == 0xFF and (head[1] & 0xE0) == 0xE0):
        return "mp3", "audio/mpeg"
    if head.startswith(b"PK" + bytes([3, 4])):
        try:
            with zipfile.ZipFile(path) as a:
                if "mimetype" in a.namelist():
                    return "epub", "application/epub+zip"
        except zipfile.BadZipFile:
            return None, "application/zip"
        return None, "application/zip"
    low = head.lower()
    if b"<html" in low or b"<!doctype html" in low:
        return "html", "text/html"
    return None, "application/octet-stream"
def _streams(body):
    out, pos = [], 0
    while True:
        s = body.find(b"stream", pos)
        if s < 0:
            break
        s += 6
        if body[s:s + 2] == bytes([13, 10]):
            s += 2
        elif body[s:s + 1] in (bytes([10]), bytes([13])):
            s += 1
        e = body.find(b"endstream", s)
        if e < 0:
            break
        out.append(body[s:e])
        pos = e + 9
    return out
def pdf_probe(path):
    with open(path, "rb") as h:
        blob = h.read(64 << 20)
    f = {"format": "pdf", "header": blob.startswith(b"%PDF-"),
         "eof": b"%%EOF" in blob[-2048:], "startxref": b"startxref" in blob,
         "encrypted": b"/Encrypt" in blob, "object_streams": b"/ObjStm" in blob,
         "pages": [], "fonts": [], "images": [], "page_count_actual": 0,
         "page_count_declared": None, "confidence": "high", "reasons": []}
    if not f["header"]:
        f["reasons"].append("PDF_HEADER_MISSING")
        f["confidence"] = "none"
        return f
    if not f["eof"] or not f["startxref"]:
        f["reasons"].append("PDF_TRUNCATED")
    if f["encrypted"]:
        f["reasons"].append("PDF_ENCRYPTED")
    objs, marks = {}, list(OBJ.finditer(blob))
    for i, m in enumerate(marks):
        stop = marks[i + 1].start() if i + 1 < len(marks) else len(blob)
        body = blob[m.end():stop]
        e = body.find(b"endobj")
        objs[int(m.group(1))] = body[:e] if e >= 0 else body
    if not objs:
        f["reasons"].append("PDF_NO_OBJECTS")
        f["confidence"] = "none"
        return f
    if f["object_streams"]:
        f["confidence"] = "low"
        f["reasons"].append("PDF_OBJECT_STREAMS_UNPARSED")
    pages = []
    for num, body in objs.items():
        head = body.split(b"stream")[0]
        if re.search(("/Type" + WS + "/Page(?![sA-Za-z])").encode(), head):
            pages.append((num, head, body))
        if re.search(("/Type" + WS + "/Pages").encode(), head):
            c = COUNT.search(head)
            if c:
                f["page_count_declared"] = int(c.group(1))
    pages.sort()
    f["page_count_actual"] = len(pages)
    for num, head, body in pages:
        box = MEDIABOX.search(head)
        mb = [float(box.group(i)) for i in range(1, 5)] if box else None
        xo = {}
        xr = re.search(("/XObject" + WS + "<<(.*?)>>").encode(), head, re.S)
        if xr:
            for name, tgt in XOBJ.findall(xr.group(1)):
                xo[name.decode()] = int(tgt)
        streams = list(_streams(body))
        cr = CONTENTS.search(head)
        if cr:
            streams += _streams(objs.get(int(cr.group(1)), b""))
        placed = {}
        for st in streams:
            for m in CMDO.finditer(st):
                a, b, c, d, e, g, name = m.groups()
                placed[name.decode()] = (abs(float(a)), abs(float(d)))
        f["pages"].append({"object": num, "mediabox_pt": mb,
                           "width_pt": None if not mb else mb[2] - mb[0],
                           "height_pt": None if not mb else mb[3] - mb[1],
                           "xobjects": xo, "placed": placed})
    for num, body in objs.items():
        head = body.split(b"stream")[0]
        if re.search(("/Type" + WS + "/Font(?![A-Za-z])").encode(), head):
            bf = BASEFONT.search(head)
            name = bf.group(1).decode() if bf else "unknown"
            fd = FONTDESC.search(head)
            emb = False
            if fd:
                emb = bool(re.search(b"/FontFile[23]?", objs.get(int(fd.group(1)), b"")))
            f["fonts"].append({"base_font": name, "embedded": emb})
        if re.search(("/Subtype" + WS + "/Image").encode(), head):
            wd, ht = WIDTH.search(head), HEIGHT.search(head)
            f["images"].append({"object": num,
                                "width_px": int(wd.group(1)) if wd else None,
                                "height_px": int(ht.group(1)) if ht else None})
    by = dict((i["object"], i) for i in f["images"])
    res = []
    for pg in f["pages"]:
        for name, (wpt, hpt) in pg["placed"].items():
            img = by.get(pg["xobjects"].get(name))
            if not img or not img["width_px"] or wpt <= 0 or hpt <= 0:
                continue
            px, py = img["width_px"] / (wpt / 72.0), img["height_px"] / (hpt / 72.0)
            res.append({"page": pg["object"], "effective_ppi": round(min(px, py), 2)})
    f["image_placements"] = res
    f["min_effective_ppi"] = min((r["effective_ppi"] for r in res), default=None)
    if f["page_count_declared"] is not None and f["page_count_declared"] != f["page_count_actual"]:
        f["reasons"].append("PDF_PAGE_COUNT_MISMATCH")
    if not f["pages"]:
        f["reasons"].append("PDF_NO_PAGES")
        if f["confidence"] == "high":
            f["confidence"] = "low"
    return f
def epub_probe(path, max_total=64 << 20, max_entry=32 << 20):
    f = {"format": "epub", "reasons": [], "chapters": [], "languages": [], "direction": None,
         "spine_count": 0, "nav_found": False, "confidence": "high",
         "mimetype_stored": False, "member_count": 0, "total_uncompressed": 0}
    try:
        a = zipfile.ZipFile(path)
    except zipfile.BadZipFile:
        f["reasons"].append("EPUB_NOT_A_ZIP")
        f["confidence"] = "none"
        return f
    with a:
        infos = a.infolist()
        f["member_count"] = len(infos)
        f["total_uncompressed"] = sum(i.file_size for i in infos)
        for i in infos:
            f["reasons"] += check_zip_member(i.filename)
        f["reasons"] += zip_bomb_reasons(infos, max_total, max_entry)
        if f["reasons"]:
            f["reasons"] = sorted(set(f["reasons"]))
            f["confidence"] = "none"
            return f
        names = a.namelist()
        if not names or names[0] != "mimetype":
            f["reasons"].append("EPUB_MIMETYPE_NOT_FIRST")
        else:
            f["mimetype_stored"] = infos[0].compress_type == zipfile.ZIP_STORED
            if not f["mimetype_stored"]:
                f["reasons"].append("EPUB_MIMETYPE_COMPRESSED")
            if a.read("mimetype").decode("ascii", "replace").strip() != "application/epub+zip":
                f["reasons"].append("EPUB_MIMETYPE_VALUE_WRONG")
        if "META-INF/container.xml" not in names:
            f["reasons"].append("EPUB_CONTAINER_MISSING")
            f["confidence"] = "none"
            return f
        try:
            cont = ET.fromstring(a.read("META-INF/container.xml"))
        except ET.ParseError:
            f["reasons"].append("EPUB_CONTAINER_MALFORMED")
            f["confidence"] = "none"
            return f
        rf = cont.findall(".//cnt:rootfile", NS)
        if not rf:
            f["reasons"].append("EPUB_ROOTFILE_MISSING")
            f["confidence"] = "none"
            return f
        opf_path = rf[0].get("full-path")
        if opf_path not in names:
            f["reasons"].append("EPUB_OPF_MISSING")
            f["confidence"] = "none"
            return f
        try:
            opf = ET.fromstring(a.read(opf_path))
        except ET.ParseError:
            f["reasons"].append("EPUB_OPF_MALFORMED")
            f["confidence"] = "none"
            return f
        base = posixpath.dirname(opf_path)
        f["languages"] = [(n.text or "").strip() for n in opf.findall(".//dc:language", NS)
                          if (n.text or "").strip()]
        if not f["languages"]:
            f["reasons"].append("EPUB_LANGUAGE_MISSING")
        manifest, nav = {}, None
        for it in opf.findall(".//opf:item", NS):
            manifest[it.get("id")] = it.get("href")
            if "nav" in (it.get("properties") or "").split():
                nav = it.get("href")
        spine = opf.find(".//opf:spine", NS)
        if spine is None:
            f["reasons"].append("EPUB_SPINE_MISSING")
            f["confidence"] = "low"
            return f
        f["direction"] = spine.get("page-progression-direction")
        refs = spine.findall("opf:itemref", NS)
        f["spine_count"] = len(refs)
        if nav is None:
            f["reasons"].append("EPUB_NAV_MISSING")
        else:
            f["nav_found"] = True
        for ref in refs:
            href = manifest.get(ref.get("idref"))
            if href is None:
                f["reasons"].append("EPUB_SPINE_ITEM_MISSING")
                continue
            full = posixpath.normpath(posixpath.join(base, href))
            if full not in names:
                f["reasons"].append("EPUB_SPINE_ITEM_MISSING")
                continue
            try:
                doc = ET.fromstring(a.read(full))
            except ET.ParseError:
                f["reasons"].append("EPUB_CONTENT_MALFORMED:" + href)
                continue
            for h in doc.findall(".//xhtml:h1", NS) + doc.findall(".//xhtml:h2", NS):
                t = "".join(h.itertext()).strip()
                if t:
                    f["chapters"].append({"title": t, "href": href})
        if not f["chapters"]:
            f["reasons"].append("EPUB_NO_CHAPTER_HEADINGS")
    f["reasons"] = sorted(set(f["reasons"]))
    return f
class _H(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.lang = self.dir = self.charset = None
        self.headings = []
        self.missing_alt = 0
        self.remote = []
        self.text = []
        self._tag = None
        self._buf = []
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "html":
            self.lang, self.dir = d.get("lang"), d.get("dir")
        elif tag == "meta" and d.get("charset"):
            self.charset = d["charset"].lower()
        elif tag in ("h1", "h2"):
            self._tag, self._buf = tag, []
        elif tag == "img" and not (d.get("alt") or "").strip():
            self.missing_alt += 1
        for k in ("src", "href"):
            v = d.get(k)
            if v and re.search(r"(?:https?:)?//", v):
                self.remote.append(v)
    def handle_endtag(self, tag):
        if tag == self._tag:
            t = "".join(self._buf).strip()
            if t:
                self.headings.append({"title": t})
            self._tag = None
    def handle_data(self, data):
        if self._tag:
            self._buf.append(data)
        if data.strip():
            self.text.append(data.strip())
def html_probe(path):
    with open(path, "rb") as h:
        blob = h.read(32 << 20)
    f = {"format": "html", "reasons": [], "confidence": "high"}
    try:
        text = blob.decode("utf-8")
        f["utf8"] = True
    except UnicodeDecodeError:
        f["utf8"] = False
        f["reasons"].append("HTML_NOT_UTF8")
        text = blob.decode("utf-8", "replace")
    p = _H()
    p.feed(text)
    joined = " ".join(p.text)
    f.update({"html_lang": p.lang, "html_dir": p.dir, "charset": p.charset,
              "chapters": p.headings, "images_missing_alt": p.missing_alt,
              "remote_refs": p.remote, "text_chars": sum(len(x) for x in p.text),
              "unicode_nfc": unicodedata.normalize("NFC", joined) == joined})
    if not p.lang:
        f["reasons"].append("HTML_LANG_MISSING")
    if not p.dir:
        f["reasons"].append("HTML_DIR_MISSING")
    if p.charset not in ("utf-8", "utf8"):
        f["reasons"].append("HTML_CHARSET_NOT_UTF8")
    if not p.headings:
        f["reasons"].append("HTML_NO_CHAPTER_HEADINGS")
    if p.missing_alt:
        f["reasons"].append("HTML_IMG_ALT_MISSING")
    if p.remote:
        f["reasons"].append("HTML_REMOTE_REFERENCE")
    if f["text_chars"] < 40:
        f["reasons"].append("HTML_TEXT_TOO_SHORT")
    if not f["unicode_nfc"]:
        f["reasons"].append("HTML_UNICODE_NOT_NFC")
    f["reasons"] = sorted(set(f["reasons"]))
    return f
BR1 = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0]
BR2 = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 0]
RATES = {3: [44100, 48000, 32000], 2: [22050, 24000, 16000], 0: [11025, 12000, 8000]}
def audio_probe(path, fmt):
    f = {"format": fmt, "reasons": [], "confidence": "high", "duration_ms": None}
    if fmt == "wav":
        try:
            with wave.open(path, "rb") as h:
                frames, rate = h.getnframes(), h.getframerate()
                f["sample_rate"] = rate
                f["channels"] = h.getnchannels()
            if not rate:
                f["reasons"].append("AUDIO_SAMPLE_RATE_ZERO")
                f["confidence"] = "none"
                return f
            f["duration_ms"] = int(round(frames * 1000.0 / rate))
            if f["duration_ms"] <= 0:
                f["reasons"].append("AUDIO_ZERO_DURATION")
        except (wave.Error, EOFError) as exc:
            f["reasons"].append("AUDIO_WAV_CORRUPT")
            f["detail"] = str(exc)
            f["confidence"] = "none"
        return f
    if fmt != "mp3":
        f["reasons"].append("AUDIO_FORMAT_UNSUPPORTED")
        f["confidence"] = "none"
        return f
    with open(path, "rb") as h:
        blob = h.read(256 << 20)
    pos = 0
    if blob[:3] == b"ID3":
        pos = 10 + (((blob[6] & 0x7F) << 21) | ((blob[7] & 0x7F) << 14) |
                    ((blob[8] & 0x7F) << 7) | (blob[9] & 0x7F))
    total, rate, frames = 0, None, 0
    while pos + 4 <= len(blob):
        if blob[pos] != 0xFF or (blob[pos + 1] & 0xE0) != 0xE0:
            pos += 1
            continue
        b1, b2 = blob[pos + 1], blob[pos + 2]
        vb, lb = (b1 >> 3) & 3, (b1 >> 1) & 3
        if vb == 1 or lb != 1:
            pos += 1
            continue
        bi, ri, pad = (b2 >> 4) & 15, (b2 >> 2) & 3, (b2 >> 1) & 1
        if ri == 3 or bi in (0, 15):
            pos += 1
            continue
        mpeg1 = vb == 3
        bitrate = (BR1 if mpeg1 else BR2)[bi] * 1000
        rate = RATES[vb][ri]
        samples = 1152 if mpeg1 else 576
        length = int(samples // 8 * bitrate / rate) + pad
        if length <= 4:
            pos += 1
            continue
        frames += 1
        total += samples
        pos += length
    f["frames"] = frames
    if not frames:
        f["reasons"].append("AUDIO_MP3_NO_FRAMES")
        f["confidence"] = "none"
        return f
    f["sample_rate"] = rate
    f["duration_ms"] = int(round(total * 1000.0 / rate))
    return f
def probe(path, fmt):
    if fmt == "pdf":
        return pdf_probe(path)
    if fmt == "epub":
        return epub_probe(path)
    if fmt == "html":
        return html_probe(path)
    if fmt in ("wav", "mp3"):
        return audio_probe(path, fmt)
    return {"reasons": ["FORMAT_UNSUPPORTED"], "confidence": "none"}
