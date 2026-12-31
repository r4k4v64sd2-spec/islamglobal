import unittest, csv, io, hashlib
from validate import validate, inspect, HEADER, AR_HEADER, sha
def fixture(rows=None,version='v1.2.3',language='tr'):
    rows=rows if rows is not None else [['42','title ar','title','text ar','text','explanation ar','explanation','benefits ar','','grade ar','reference ar','grade','reference','tr','https://hadeethenc.com/tr/browse/hadith/42']]
    p=io.StringIO(newline='');w=csv.writer(p)
    w.writerow([f"# Source: https://hadeethenc.com/{language}\n# Last update: 2026-01-01 00:00:00 ({version})\n# Check for updates: https://hadeethenc.com/en/check/{language}/{version}\n# PLEASE DON'T REMOVE THIS IMPORTANT INFORMATION!"]+['']*14)
    w.writerow(HEADER);w.writerows(rows)
    b=p.getvalue().encode();u=f'<p class="status-card__text">The verion &apos;{version[1:]}&apos; of the translation &apos;{language}&apos; is up to date ✓</p>'.encode()
    return b,{'provider_code':'tr','version':'v1.2.3','rows':len(rows),'sha256':sha(b),'version_check_sha256':sha(u)},u
def edit(raw,info,old,new):
    b=raw.replace(old,new);return b,dict(info,sha256=sha(b))
class Test(unittest.TestCase):
    def test_accept(self):
        b,i,u=fixture();self.assertEqual(validate(b,i,u),{'records':1,'empty_translated_benefits':1,'publishable':False})
    def test_hash(self):
        b,i,u=fixture(); self.assertRaises(ValueError,validate,b+b' ',i,u)
    def test_version_evidence_hash(self):
        b,i,u=fixture();self.assertRaises(ValueError,validate,b,i,u+b' ')
    def test_stale(self):
        b,i,u=fixture();u=u.replace(b'up to date',b'outdated');self.assertRaises(ValueError,validate,b,dict(i,version_check_sha256=sha(u)),u)
    def test_missing_notice(self):
        b,i,u=fixture();b,i=edit(b,i,b'PLEASE DON',b'NO DON');self.assertRaises(ValueError,validate,b,i,u)
    def test_wrong_schema(self):
        b,i,u=fixture();b,i=edit(b,i,b'title_ar,',b'changed,');self.assertRaises(ValueError,validate,b,i,u)
    def test_wrong_language(self):
        b,i,u=fixture();b,i=edit(b,i,b',tr,https',b',en,https');self.assertRaises(ValueError,validate,b,i,u)
    def test_external_link(self):
        b,i,u=fixture();b,i=edit(b,i,b'https://hadeethenc.com/tr/browse',b'https://example.org/tr/browse');self.assertRaises(ValueError,validate,b,i,u)
    def test_duplicate(self):
        b,i,u=fixture();data=b.splitlines(keepends=True)[-1];b+=data;i=dict(i,sha256=sha(b),rows=2);self.assertRaises(ValueError,validate,b,i,u)
    def test_empty_required(self):
        b,i,u=fixture();b,i=edit(b,i,b',text,',b',,');self.assertRaises(ValueError,validate,b,i,u)
    def test_bad_id(self):
        b,i,u=fixture();b,i=edit(b,i,b'42,title',b'0,title');self.assertRaises(ValueError,validate,b,i,u)
    def test_missing_row(self):
        b,i,u=fixture();self.assertRaises(ValueError,validate,b,dict(i,rows=2),u)
    def test_quarantine(self):
        b,i,u=fixture();b,i=edit(b,i,b',explanation ar,explanation,',b',explanation ar,,')
        r,ids=inspect(b,i,u)
        self.assertEqual(r['missing_explanations'],1)
        self.assertEqual(r['intake_status'],'quarantined_missing_explanation')
        self.assertFalse(r['publishable'])
        self.assertRaises(ValueError,validate,b,i,u)
    def ar_fixture(self):
        b,i,u=fixture(language='ar')
        out=io.StringIO(newline='');w=csv.writer(out)
        source=next(csv.reader(io.StringIO(b.decode())))[0]
        w.writerow([source]+['']*8);w.writerow(AR_HEADER)
        w.writerow(['42','title','text','explanation','','','grade','reference','https://hadeethenc.com/ar/browse/hadith/42'])
        b=out.getvalue().encode()
        return b,dict(i,provider_code='ar',sha256=sha(b)),u
    def test_arabic_original(self):
        b,i,u=self.ar_fixture();r,ids=inspect(b,i,u)
        self.assertEqual((r['records'],r['missing_word_meanings'],r['empty_benefits']),(1,1,1))
        self.assertEqual(ids,{'42'})
        self.assertFalse(r['publishable'])
    def test_arabic_wrong_link(self):
        b,i,u=self.ar_fixture();b,i=edit(b,i,b'/ar/browse',b'/tr/browse')
        self.assertRaises(ValueError,inspect,b,i,u)
    def test_arabic_missing_text(self):
        b,i,u=self.ar_fixture();b,i=edit(b,i,b',text,',b',,')
        self.assertRaises(ValueError,inspect,b,i,u)
if __name__=='__main__':unittest.main()
