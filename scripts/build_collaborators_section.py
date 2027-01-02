#!/usr/bin/env python3
"""Render named collaborators only after documented mutual support and naming consent.

This gate checks registry structure and dates, not the truth of an agreement.
The maintainer must independently verify both written records before entry.
Never include raw correspondence, personal contact information or private identifiers.
"""
import argparse
import datetime as dt
import html
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / "portfolio/islamglobal-collaborators.json"
PAGE = ROOT / "site/iletisim.html"
START = '<section class="ig-doors ig-partners" id="ortaklarimiz"'
POLICY = "mutual_contribution_and_explicit_public_naming_consent_only"
FIELDS = {"id", "kind", "name", "scope_tr", "scope_en", "confirmed_on",
          "consent_on", "valid_through", "contribution_confirmed",
          "public_naming_consent", "agreement_sha256", "consent_sha256",
          "public_url"}
def require(condition, message):
    if not condition:
        raise ValueError(message)

def date(value):
    require(type(value) is str and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value), "ISO date required")
    return dt.date.fromisoformat(value)

def clean(value, name, maximum):
    require(type(value) is str and 1 <= len(value.strip()) <= maximum, name)
    # Reject contact addresses, links and markup in free-text fields.
    require(not any(c in value for c in ("@", "<", ">", "\n", "\r", "://")), name+" must be plain public text")
    return value.strip()

def validate(data, today=None):
    today = today or dt.date.today()
    require(type(data) is dict and set(data) == {"schema", "policy", "language_target", "records"}, "registry schema")
    require(type(data["schema"]) is int and data["schema"] == 1 and data["policy"] == POLICY, "registry policy")
    require(type(data["language_target"]) is int and data["language_target"] == 181, "language target")
    require(type(data["records"]) is list, "records must be a list")
    ids, active, names = set(), [], set()
    for record in data["records"]:
        require(type(record) is dict and set(record) == FIELDS, "only declared public metadata and evidence commitments permitted")
        require(type(record["id"]) is str and re.fullmatch(r"IG-C-[0-9]{4,}", record["id"]), "invalid collaborator ID")
        require(record["id"] not in ids, "duplicate ID")
        ids.add(record["id"])
        require(record["kind"] in ("institution", "individual"), "unknown contributor type")
        name = clean(record["name"], "name", 140)
        require(name.casefold() not in names, "duplicate contributor")
        names.add(name.casefold())
        clean(record["scope_tr"], "scope_tr", 300)
        clean(record["scope_en"], "scope_en", 300)
        require(record["contribution_confirmed"] is True, "mutual confirmation required")
        require(record["public_naming_consent"] is True, "explicit written naming consent required")
        for key in ("agreement_sha256", "consent_sha256"):
            require(type(record[key]) is str and re.fullmatch(r"[0-9a-f]{64}", record[key]) and int(record[key], 16) != 0, key)
        c, n = date(record["confirmed_on"]), date(record["consent_on"])
        require(c <= today and n <= today, "future-dated approval")
        expiry = date(record["valid_through"]) if record["valid_through"] is not None else None
        require(expiry is None or expiry >= max(c, n), "invalid expiry")
        url = record["public_url"]
        if url is not None:
            require(type(url) is str and not re.search(r"\s",url), "invalid public URL")
            parsed = urlsplit(url)
            require(parsed.scheme == "https" and parsed.hostname and parsed.username is None and parsed.password is None and not parsed.query and not parsed.fragment, "only public HTTPS landing page allowed")
        if expiry is None or expiry >= today:
            active.append(record)
    return active

def render(data, today=None):
    active = validate(data, today)
    escape = html.escape
    out = [f'<section class="ig-doors ig-partners" id="ortaklarimiz" aria-labelledby="ig-partners" data-confirmed-count="{len(active)}">',
           '<p class="ig-partners-kicker">İLİM · KATKI · EMANET</p>',
           '<h2 id="ig-partners">İşbirlikçi Yoldaşlarımız</h2>',
           '<p>İslâmî bilgiye eşit erişim hedefimize emek veren bireylerin ve kurumların doğrulanmış iş birliği alanları burada yer alacaktır.</p>']
    if not active:
        out += ['<div class="ig-partner-empty" aria-label="İş birliği durumu"><strong>0</strong><p><b>Henüz ilan edilmiş, karşılıklı teyitli ve adı için yazılı yayın izni alınmış iş birliği yok.</b><br>Gönüllü katkı davetleri ve görüşmeler devam edebilir; yanıt almak tek başına ortaklık sayılmaz.</p></div>']
    else:
        for r in active:
            typetr = "Kurum" if r["kind"] == "institution" else "Bireysel katkı"
            typeen = "Institution" if r["kind"] == "institution" else "Individual contribution"
            endtr = "Yazılı izin kapsamı geçerlidir" if r["valid_through"] is None else "Yayın izni sonu: "+r["valid_through"]
            enden = "Within the written permission scope" if r["valid_through"] is None else "Naming permission through: "+r["valid_through"]
            out += [f'<article class="ig-partner-record"><p class="ig-partners-kicker">{typetr}</p><h3>{escape(r["name"])}</h3>',
                    f'<p>{escape(r["scope_tr"])}</p><p class="ig-partner-date">Teyit: <time datetime="{r["confirmed_on"]}">{r["confirmed_on"]}</time> · {endtr}</p>',
                    f'<p lang="en">{typeen}: {escape(r["scope_en"])}. {enden}.</p>']
            if r["public_url"]:
                out.append(f'<p><a href="{escape(r["public_url"], quote=True)}" rel="noopener noreferrer">Kamuya açık kaynak</a></p>')
            out.append('</article>')
    out += ['<div class="ig-partner-steps"><h3>Katkıların doğrulanma ilkeleri</h3>',
            '<p><b>1 · Alanı belirle.</b> Özgün eser, çeviri, ilmî tahkik, dijital arşiv, yazılım veya erişilebilirlik.</p>',
            '<p><b>2 · Teyit et.</b> Karşılıklı mutabakat, katkının kapsamı ve geçerli haklar yazılı olarak belgelenir.</p>',
            '<p><b>3 · İzinle duyur.</b> Adın bu sayfada gösterilmesine ayrıca yazılı izin gerekir; izin süresi bittiğinde veya geri alındığında isim kaldırılır.</p></div>',
            '<p class="ig-partner-boundary">Davet, alındı bildirimi, gönüllülük teklifi ve koşullu telif izni ortaklık değildir. Sınırlı bir iş birliği, tüm sitenin ilmî onayı, resmî temsil veya mali destek anlamına gelmez. Kişisel e-posta ve özel yazışmalar yayımlanmaz.</p>',
            '<p><strong>181 dil hedefi:</strong> Bu bölüm şu anda Türkçe ve İngilizce açıklamalar içerir; diğer dillerde eşdeğerlik doğrulanmış değildir.</p>',
            '<div lang="en" class="ig-partner-english"><h3>Our collaborating companions</h3><p>Only mutually confirmed contributions with explicit written permission to publish a name are displayed. Invitations, acknowledgements, offers and conditional licences are not partnerships or endorsements. Support is limited to the agreed scope. Private correspondence and contact information are never displayed.</p>']
    out += ['<p>No publicly nameable confirmed contributor is recorded yet.</p>' if not active else f'<p>{len(active)} publicly nameable confirmed contributor(s) within the documented scope.</p>',
            '<p>181-language target; Turkish and English explanations currently prepared, other languages not verified.</p></div>',
            '</section>']
    return "\n".join(out)

def apply(page, section):
    # Keep the existing stable contact route and fragment, not a separate site.
    pattern = r'<section class="ig-doors(?: ig-partners)?" id="ortaklarimiz"[^>]*>.*?</section>'
    result, count = re.subn(pattern, lambda m: section, page, flags=re.S)
    require(count == 1, "collaborators section must exist exactly once")
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    data = json.loads(REG.read_text(encoding="utf-8"))
    old = PAGE.read_text(encoding="utf-8")
    section = render(data)
    new = apply(old, section)
    if args.check:
        require(old == new, "stale public collaborator section")
        print(f"Collaborator publication gate passed: {len(validate(data))} active consents; no private contact data rendered.")
    else:
        PAGE.write_text(new, encoding="utf-8")

if __name__ == "__main__":
    main()
