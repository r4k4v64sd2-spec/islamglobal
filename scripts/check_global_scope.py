"""Reject unrelated project data and personal locality in public ISLAMGLOBAL artifacts."""
from pathlib import Path
import re,zipfile,json
ROOT=Path(__file__).resolve().parents[1]
TEXT={'.html','.js','.json','.css','.csv','.txt','.xml','.webmanifest'}
FORBIDDEN=re.compile(r'\b(?:globalwep|vaulta|coinglobal|dataglobal|neuropediaglobal|truthguardglobal|negros|dumaguete|mindanao|tanjay|sibulan|bacolod|manila|shopee)\b|iacvawc\.gov\.ph|raw\.githubusercontent\.com',re.I)
def check(label,s):
    m=FORBIDDEN.search(s)
    assert not m,(label,m.group() if m else '')
def inspect(root):
    n=0
    for p in sorted(root.rglob('*')):
        if not p.is_file():continue
        if p.suffix in TEXT or p.name=='_headers':
            check(str(p.relative_to(root)),p.read_text(encoding='utf-8-sig'));n+=1
        elif p.suffix=='.zip':
            with zipfile.ZipFile(p) as z:
                for e in z.infolist():
                    if Path(e.filename).suffix in TEXT:
                        check(p.name+'::'+e.filename,z.read(e).decode('utf-8-sig'));n+=1
    return n
def main():
    assert (ROOT/'review/globalwep-progress-legacy.html').is_file()
    assert 'GLOBALWEP · İlerleme' in (ROOT/'review/globalwep-progress-legacy.html').read_text()
    d=json.loads((ROOT/'site/ders-katalogu.json').read_text());b=json.loads((ROOT/'site/ders-metinleri.json').read_text())
    assert len(d['lessons'])==len(b)==473-len(json.loads((ROOT/'review/islamglobal-editorial-withdrawals.json').read_text())['records']) and d['review']=='pending'
    assert all(x['refs'] and all(type(i)==int and 0<=i<len(d['sources']) for i in x['refs']) for x in d['lessons'])
    assert 'Filipinler' not in b['IG-26-T009'] and 'Filipinler' not in b['IG-26-T010']
    assert all('guide:ph-help'!=x['id'] for x in d['sources'])
    country=(ROOT/'site/dunya-kurumlari.html').read_text()
    assert len(re.findall(r'id="region-[A-Z]{2}"',country))==250
    assert 'id="region-PH"' in country and 'id="region-XK"' in country
    assert (ROOT/'site/language-gaps.html').read_text().count('<th scope="row"')==181
    assert 'Cebuano' in (ROOT/'site/language-gaps.html').read_text()
    contact=(ROOT/'site/iletisim.html').read_text()
    donation=re.search(r'<details><summary>Destek ilkeleri</summary>(.*?)</details>',contact,re.S)
    assert donation and all(x in donation[1] for x in ('dört ayrı kısıtlı fon','savaş ve afet mağdurları','ihtiyaç sahibi ilim öğrencileri','cami ve mescit yapımı','gönüllü kitap fonu','Filistin öncelikli','dünyanın diğer bölgelerindeki','fonlar karıştırılmaz','iki bağımsız insan onayı'))
    for path in ('site/destek.html','deploy/holding-20261230/index.html','deploy/holding-20261230/app/index.html'):
        page=(ROOT/path).read_text(); section=page.split('id="bagis"',1)[1].split('</section>',1)[0]
        assert all(x in section for x in ('1 · Savaş ve afet mağdurları','2 · İhtiyaç sahibi ilim öğrencileri','3 · Cami ve mescit yapımı','4 · Dünya çapında bedelsiz kitap basımı ve dağıtımı','bağışçının seçtiği her fonun kendi amacı içinde önceliklendirilir','bağış kabulü ve ödeme kapalı')),path
    for bad in ('Dumaguete', 'Mindanao', 'Vaulta', 'https://raw.githubusercontent.com/test'):
        try:check('fixture',bad)
        except AssertionError:pass
        else:raise AssertionError('accepted out-of-scope fixture')
    assert 'UTC</time>' in (ROOT/'deploy/holding-20261230/index.html').read_text()
    n=inspect(ROOT/'site')+inspect(ROOT/'deploy/holding-20261230')
    print(f'{n} public text assets / portable entries scoped; prior private ledger preserved, four reject cases, 181 language and 250 territory targets intact')
if __name__=='__main__':main()
