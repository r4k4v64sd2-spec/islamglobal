"""Private ISLAMGLOBAL research snapshot. Run with --export PATH to keep a new SQLite copy outside site/."""
from argparse import ArgumentParser
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import re
import json
import sqlite3
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from build_lesson_catalog import (SITE, PORT, build, doc, inventory, diyanet_tafsir_key,
                                  TAFSIR_EDITIONS, tafsir_key, lesson_links, check_locator, surah_index, scope_withdrawn)

SCHEMA = """
PRAGMA user_version=2;
PRAGMA foreign_keys=ON;
CREATE TABLE areas(id INTEGER PRIMARY KEY, title TEXT NOT NULL, subject_group TEXT NOT NULL);
CREATE TABLE topics(id TEXT PRIMARY KEY, area INTEGER REFERENCES areas NOT NULL, ordinal INTEGER NOT NULL,
                    title TEXT NOT NULL, UNIQUE(area,ordinal));
CREATE TABLE scope_withdrawn(id TEXT PRIMARY KEY REFERENCES topics);
CREATE TABLE lessons(id TEXT PRIMARY KEY, topic TEXT UNIQUE REFERENCES topics, area INTEGER REFERENCES areas,
                     title TEXT NOT NULL, question TEXT NOT NULL, url TEXT NOT NULL UNIQUE,
                     language TEXT NOT NULL, body TEXT NOT NULL, revision TEXT NOT NULL);
CREATE TABLE sources(id TEXT PRIMARY KEY, kind TEXT NOT NULL, label TEXT NOT NULL, url TEXT NOT NULL UNIQUE,
                     revision TEXT NOT NULL, external_edition TEXT, rights_evidence TEXT, verified_at TEXT);
CREATE TABLE reference_review(source TEXT PRIMARY KEY REFERENCES sources, document_url TEXT NOT NULL,
    document_type TEXT NOT NULL, scope_note TEXT NOT NULL, checked_on TEXT NOT NULL,
    decision TEXT NOT NULL CHECK(decision IN ('pending','needs_permission')));
CREATE TABLE hadith_index(source TEXT PRIMARY KEY REFERENCES sources, collection TEXT NOT NULL,
                          locator TEXT NOT NULL, concordance TEXT, UNIQUE(collection,locator));
CREATE TABLE hadith_alias(id TEXT PRIMARY KEY, source TEXT NOT NULL REFERENCES hadith_index);
CREATE TABLE source_grading(source TEXT REFERENCES hadith_index NOT NULL,
                            authority TEXT NOT NULL, note TEXT NOT NULL, PRIMARY KEY(source,authority));
CREATE TABLE terms(lesson TEXT PRIMARY KEY REFERENCES lessons, arabic TEXT NOT NULL UNIQUE, turkish TEXT NOT NULL);
CREATE TABLE tafsir_index(source TEXT PRIMARY KEY REFERENCES sources, verse TEXT NOT NULL REFERENCES sources, edition TEXT NOT NULL);
CREATE VIEW glossary AS SELECT t.arabic,t.turkish,l.title,l.id,l.url FROM terms t JOIN lessons l ON l.id=t.lesson;
CREATE TABLE citations(lesson TEXT REFERENCES lessons NOT NULL, source TEXT REFERENCES sources NOT NULL,
                       ordinal INTEGER NOT NULL, PRIMARY KEY(lesson,source), UNIQUE(lesson,ordinal));
CREATE TABLE original_links(lesson TEXT REFERENCES lessons NOT NULL, ordinal INTEGER NOT NULL,
                            label TEXT NOT NULL, url TEXT NOT NULL, PRIMARY KEY(lesson,ordinal));
CREATE TABLE reviewers(id TEXT PRIMARY KEY, public_credit TEXT NOT NULL, specialty TEXT NOT NULL);
CREATE TABLE review_events(id INTEGER PRIMARY KEY, lesson TEXT REFERENCES lessons NOT NULL,
                           revision TEXT NOT NULL, discipline TEXT NOT NULL, reviewer TEXT REFERENCES reviewers NOT NULL,
                           finding TEXT NOT NULL, decided_at TEXT NOT NULL, evidence TEXT NOT NULL);
CREATE TABLE archive(path TEXT PRIMARY KEY, digest TEXT NOT NULL, data BLOB NOT NULL);
CREATE VIEW curriculum_status AS
  SELECT t.id,t.area,t.ordinal,t.title,l.url,
         CASE WHEN w.id IS NOT NULL THEN 'scope_withdrawn' WHEN l.id IS NULL THEN 'outline' ELSE 'draft' END AS material
  FROM topics t LEFT JOIN lessons l ON l.topic=t.id LEFT JOIN scope_withdrawn w ON w.id=t.id;
CREATE VIEW source_impact AS
  SELECT s.id AS source,s.label,l.id AS lesson,l.title,l.revision,l.url
  FROM citations c JOIN sources s ON c.source=s.id JOIN lessons l ON c.lesson=l.id;
CREATE VIEW review_queue AS
  SELECT l.id,l.revision,l.title,l.url,'pending' AS status
  FROM lessons l WHERE NOT EXISTS (
    SELECT 1 FROM review_events e WHERE e.lesson=l.id AND e.revision=l.revision AND e.discipline='scholarship'
  );

 CREATE TABLE plan (id TEXT PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL, acceptance TEXT NOT NULL,
    initial_state TEXT, record TEXT NOT NULL, accepted_evidence TEXT);
 CREATE TABLE centers(id INTEGER PRIMARY KEY, title TEXT NOT NULL);
 CREATE TABLE feature_center(feature TEXT PRIMARY KEY REFERENCES plan, center INTEGER NOT NULL REFERENCES centers);
 CREATE TABLE plan_area(item TEXT REFERENCES plan NOT NULL, area INTEGER REFERENCES areas NOT NULL, PRIMARY KEY(item,area));
 CREATE TABLE plan_link(item TEXT REFERENCES plan NOT NULL, prerequisite TEXT REFERENCES plan NOT NULL,
    PRIMARY KEY(item,prerequisite), CHECK(item<>prerequisite));
 CREATE TABLE languages(tag TEXT PRIMARY KEY, translation_evidence TEXT);
 CREATE TABLE snapshot(name TEXT PRIMARY KEY,value TEXT NOT NULL);
 CREATE VIEW coverage AS SELECT a.id,a.title,count(t.id) AS planned,count(l.id) AS drafted,count(t.id)-count(l.id) AS outline_only
   FROM areas a JOIN topics t ON t.area=a.id LEFT JOIN lessons l ON l.topic=t.id GROUP BY a.id;
 CREATE VIEW next_topics AS SELECT c.id,a.title AS subject,c.title AS topic FROM curriculum_status c JOIN areas a ON c.area=a.id
   WHERE c.material='outline' ORDER BY c.area,c.ordinal;
 CREATE VIEW linked_lessons AS SELECT p.id,p.title,t.id AS topic,l.id AS lesson,l.url
    FROM plan p JOIN plan_area pa ON p.id=pa.item JOIN topics t ON pa.area=t.area LEFT JOIN lessons l ON l.topic=t.id;
 CREATE VIEW pending_evidence AS SELECT id,kind,title,acceptance FROM plan WHERE accepted_evidence IS NULL;
 CREATE VIEW pending_source_rights AS SELECT id,kind,url,label FROM sources WHERE rights_evidence IS NULL;
 CREATE VIEW missing_translation_evidence AS SELECT tag FROM languages WHERE translation_evidence IS NULL;

CREATE VIRTUAL TABLE search USING fts5(id UNINDEXED, title, question, body, tokenize='unicode61 remove_diacritics 2');
"""


def digest(text):
    return sha256(text.encode('utf-8')).hexdigest()



def add_plan(c):
    """Attach the original scope without treating a plan row as an implementation."""
    ops = doc(PORT / 'islamglobal-requirement-crosswalk.json')
    feat = doc(PORT / 'islamglobal-2027-features.json')
    ext = doc(PORT / 'islamglobal-expansion-30.json')
    languages = doc(PORT / 'islamglobal-topic-locale-index.json')['locale_tags']
    c.executemany('INSERT INTO centers VALUES (?,?)',[(x['id'],x['title']) for x in feat['centers']])
    for kind,rows in [('ana',ops['operational']),('genişleme',ext['areas']),('özellik',feat['features']),('ek',ops['refinements'])]:
        for row in rows:
            key=row['id']
            c.execute("INSERT INTO plan VALUES (?,?,?,?,?,?,NULL)",(key,kind,row.get('title',row.get('requirement')),row['acceptance'],row.get('status',row.get('acceptance_state')),json.dumps(row, ensure_ascii=False, sort_keys=True)))
            if 'center' in row:c.execute('INSERT INTO feature_center VALUES (?,?)',(key,row['center']))
            c.executemany("INSERT INTO plan_area VALUES (?,?)",[(key,int(a.split('-')[1])) for a in row.get('area_tasks',[])])
            edges=row.get('operational',[])+row.get('features',[])+([row['expansion']] if 'expansion' in row else [])
            c.executemany("INSERT INTO plan_link VALUES (?,?)",[(key,x) for x in edges])
    c.executemany("INSERT INTO languages VALUES (?,NULL)", [(tag,) for tag in languages])
    c.executemany("INSERT INTO snapshot VALUES (?,?)", [
        ("project", "ISLAMGLOBAL"), ("production_ready", "false"), ("review", "private_draft"),
        ("scope", "Ders arşivi ve plan kaydı. Üretim yedeği veya kabul belgesi değildir.")])
    assert not c.execute("""WITH RECURSIVE reach(a,b) AS (
       SELECT item,prerequisite FROM plan_link UNION
       SELECT a,prerequisite FROM reach JOIN plan_link ON b=item)
       SELECT a FROM reach WHERE a=b""").fetchall()


def fill(db):
    raw = {}
    book = build(raw)
    assert book == doc(SITE / 'ders-katalogu.json') and not book['production_ready']
    texts = doc(SITE / 'ders-metinleri.json')
    assert set(texts) == set(raw)
    db.executescript(SCHEMA)
    areas = doc(SITE / 'curriculum.json')['areas']
    db.executemany('INSERT INTO areas VALUES (?,?,?)', [(x['id'], x['title'], x['group']) for x in areas])
    rows = inventory()
    db.executemany('INSERT INTO topics VALUES (?,?,?,?)',
                   [(x['id'], x['area_id'], int(x['id'].split('-T')[1]), x['title']) for x in rows])
    db.executemany("INSERT INTO scope_withdrawn VALUES (?)", [(i,) for i in scope_withdrawn()])
    add_plan(db)
    files = {'yayin-kontrol.html','yayin-kontrol.css','yayin-kontrol.js','kisa.html', 'kisa.js', 'kisa.css', 'kuran-delil.html', 'kuran-delil.js', 'tarih-seridi.html', 'tarih-seridi.js', 'kaynak-sinavi.html', 'kaynak-sinavi.js', 'uygulama.html', 'uygulama.js', 'curriculum.json', 'ders-katalogu.json', 'ders-metinleri.json', 'ders-okuma.css',
             'academy.js', 'academy.css', 'bilgi-bankasi.js', 'bilgi-bankasi.html', 'ig-reader.webmanifest', 'ig-book.svg'}
    # A WebKit preview used to request the production manifest without any user action.
    for page in ('index.html', 'akademi.html'):
        head = (SITE / page).read_text(encoding='utf-8').split('</head>')[0]
        assert '<link rel="manifest" href="/ig-reader.webmanifest">' in head
        assert '<link rel="icon" href="/ig-book.svg">' in head
        assert not re.search(r'<(?:link|script) [^>]*(?:href|src)="(?:https?:)?//', head, re.I)
    manifest = doc(SITE / 'ig-reader.webmanifest')
    assert manifest['start_url'] == manifest['scope'] == '/'
    assert [i['src'] for i in manifest['icons']] == ['/ig-book.svg']
    revisions = {}
    for record in book['sources']:
        key = record['id']
        # Fingerprint the reference metadata only. No remote manuscript or edition is copied.
        rev = digest('\n'.join([key,record['kind'],record['label'],record['url']]))
        if 'assessments' in record or 'concordance' in record or 'also_numbered' in record:
            rev = digest(rev + json.dumps(record, ensure_ascii=False, sort_keys=True))
        revisions[key] = rev
        db.execute('INSERT INTO sources VALUES (?,?,?,?,?,NULL,NULL,NULL)',
                   (key, record['kind'], record['label'], record['url'], rev))
        if key.startswith('hadith:'):
            _, collection, locator = key.split(':')
            db.execute('INSERT INTO hadith_index VALUES (?,?,?,?)',
                       (key,collection,locator,record.get('concordance')))
            db.executemany('INSERT INTO hadith_alias VALUES (?,?)',
                           [('hadith:'+collection+':'+n,key) for n in record.get('also_numbered',[])])
            db.executemany('INSERT INTO source_grading VALUES (?,?,?)',
                           [(key,person,note) for person,note in record.get('assessments',[])])
    # Document scope only. Permission and approval evidence must be supplied separately.
    db.executemany("INSERT INTO reference_review VALUES (?,?,?,?,'2026-12-22',?)", [
        ('diyanet:kuran-yolu:40:78','https://kuran.diyanet.gov.tr/kuran?ayet=78&mode=tefsir&sure=40',
         'passage','Mü’min 40/78 ile eşleştirildi. Eski Bakara 2/60 bağlantısı farklı bir âyete gidiyordu.','pending'),
        ('ms:dead-sea-scrolls:featured','https://www.deadseascrolls.org.il/terms?locale=en_US',
         'terms','İsrail Eski Eserler Kurumunun kullanım şartları. Görsel çoğaltma ve gösterim için yazılı izin araştırılmalı.','needs_permission'),
        ('ms:codex-sinaiticus:overview','https://codexsinaiticus.org/en/copyright.aspx',
         'indexed_notice','Dizin kaydı. Dijital görüntü ve açıklamalar için ilgili koleksiyonun şartları ayrıca doğrulanmalı.','pending'),
        ('diyanet:namaz-ilmihali:144','https://namaz.diyanet.gov.tr/namaz/assets/dosya/Namaz_ilmihali_2011%28SON%29.pdf#page=2',
         'imprint','İsmail Karagöz ve Halil Altuntaş. Namaz İlmihali, DİB, 4. baskı, Ankara 2011. ISBN 978-975-19-4125-1.','pending'),
        ('diyanet:4218:147','https://dijital.diyanet.gov.tr/File/Download?id=4218&path=4218_1.pdf#page=147',
         'indexed_page','Temel Dinî Bilgiler. Dizinde PDF sayfa 147, basılı sayfa 146. Tam baskı ve hak bilgisi teyit bekliyor.','pending'),
        ('diyanet:hac-umre','https://hacumre.diyanet.gov.tr/','portal',
         'Hac ve Umre Hizmetleri. Program yılı ve hareket ülkesi kontrol edilmelidir.','pending'),
        ('sa-moh:pilgrims-health','https://www.moh.gov.sa/en/HealthAwareness/Pilgrims-Health/Pages/default.aspx',
         'portal','Suudi Arabistan Sağlık Bakanlığı. Yolculuk türü ve sezonu kullanımdan önce yeniden kontrol edilmelidir.','pending')])
    for key in revisions:
        if key.startswith('tafsir:'):
            _, edition, passage = key.split(':', 2)
            db.execute('INSERT INTO tafsir_index VALUES (?,?,?)',
                       (key, 'q:'+passage, TAFSIR_EDITIONS[edition]))
    for item in book['lessons']:
        key = item['id']
        topic = key if '-T' in key else None
        area = None if key.startswith('IG-F-') else int(key.split('-')[1])
        page = item['url'].split('#')[0][1:]
        files.add(page if page.endswith('.html') else page + '.html')
        sources = [book['sources'][n]['id'] for n in item['refs']]
        rev = digest('\n'.join([key, item['title'], item['url'], raw[key]] + [revisions[k] for k in sources]))
        db.execute('INSERT INTO lessons VALUES (?,?,?,?,?,?,?,?,?)',
                   (key, topic, area, item['title'], item['question'], item['url'], 'tr', texts[key], rev))
        if 'term' in item:
            db.execute('INSERT INTO terms VALUES (?,?,?)', (key,item['term']['ar'],item['term']['tr']))
        db.execute('INSERT INTO search VALUES (?,?,?,?)', (key, item['title'], item['question'], texts[key]))
        db.executemany('INSERT INTO citations VALUES (?,?,?)', [(key,x,n) for n,x in enumerate(sources,1)])
        links = lesson_links(raw[key])
        db.executemany('INSERT INTO original_links VALUES (?,?,?,?)',
                       [(key,n,label,url) for n,(url,label) in enumerate(links,1)])
    for name in sorted(files):
        data = (SITE / name).read_bytes()
        db.execute('INSERT INTO archive VALUES (?,?,?)', (name,sha256(data).hexdigest(),data))
    db.commit()
    return book


def verify(db, book, directory):
    assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
    assert db.execute('PRAGMA foreign_key_check').fetchall() == []
    count = lambda table: db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0]
    assert count('topics') == count('curriculum_status') == len(inventory())
    assert count('lessons') == len(book['lessons']) == count('review_queue')
    assert count('plan') == count('pending_evidence') >= 246
    assert count('feature_center') >= 105
    assert count('languages') == count('missing_translation_evidence') >= 181
    assert db.execute("SELECT SUM(planned) FROM coverage").fetchone()[0] == count('topics')
    assert db.execute("SELECT SUM(drafted) FROM coverage").fetchone()[0] + count('next_topics') + count('scope_withdrawn') == count('topics')
    assert count('terms') == count('glossary') == sum('term' in x for x in book['lessons']) >= 26
    assert count('tafsir_index') == sum(s['kind']=='Tefsir' for s in book['sources']) >= 43
    assert db.execute("SELECT count(*) FROM tafsir_index WHERE verse='q:18:22' AND edition IN ('ar-muyassar','ar-saadi')").fetchone()==(2,)
    assert db.execute("SELECT count(*) FROM archive WHERE path IN ('uygulama.html','uygulama.js')").fetchone()==(2,)
    assert db.execute("SELECT count(*) FROM archive WHERE path IN ('kaynak-sinavi.html','kaynak-sinavi.js','sahabe-dersleri.html','alimler-dersleri.html')").fetchone()==(4,)
    assert db.execute("SELECT count(*) FROM citations WHERE source='dergipark:karataysad:807069' AND lesson='IG-24-T009'").fetchone()==(1,)
    assert db.execute("SELECT count(*) FROM archive WHERE path IN ('tarih-seridi.html','tarih-seridi.js','tarih-dersleri.html','aile-dersleri.html')").fetchone()==(4,)
    assert db.execute("SELECT count(*) FROM archive WHERE path IN ('kisa.html','kisa.js','kisa.css','kuran-delil.html','kuran-delil.js','genclik-dersleri.html','psikoloji-dersleri.html')").fetchone()==(7,)
    assert db.execute("SELECT count(*) FROM archive WHERE path IN ('saglik-dersleri.html','beslenme-dersleri.html')").fetchone()==(2,)
    assert db.execute("SELECT count(*) FROM sources WHERE kind='Kurul ve belge'").fetchone()==(4,)
    assert db.execute("SELECT count(*) FROM archive WHERE path IN ('egitim-dersleri.html','ekonomi-dersleri.html')").fetchone()==(2,)
    assert db.execute("SELECT count(*) FROM sources WHERE kind='Araştırma ve ekonomi'").fetchone()==(20,)
    assert db.execute("SELECT count(*) FROM archive WHERE path IN ('muamelat-dersleri.html','toplum-dersleri.html')").fetchone()==(2,)
    assert db.execute("SELECT count(*) FROM sources WHERE kind='Hukuk ve haklar'").fetchone()==(7,)
    assert db.execute("SELECT count(*) FROM archive WHERE path IN ('davet-dersleri.html','doga-dersleri.html')").fetchone()==(2,)
    assert db.execute("SELECT count(*) FROM sources WHERE kind='Dinler ve doğa'").fetchone()==(12,)
    for name in ('ders-katalogu.json','ders-metinleri.json'):
        assert sha256((SITE/name).read_bytes()).hexdigest() in (SITE/'yayin-kontrol.html').read_text(encoding='utf-8')
    assert db.execute("SELECT count(*) FROM archive WHERE path IN ('evren-dersleri.html','bilim-dersleri.html')").fetchone()==(2,)
    assert db.execute("SELECT count(*) FROM sources WHERE kind='Bilim ve yöntem'").fetchone()==(19,)
    assert db.execute("SELECT count(*) FROM archive WHERE path IN ('teknoloji-dersleri.html','felsefe-dersleri.html')").fetchone()==(2,)
    assert db.execute("SELECT count(*) FROM sources WHERE kind='Dijital dünya ve felsefe'").fetchone()==(17,)
    assert db.execute("SELECT count(*) FROM archive WHERE path IN ('omur-dersleri.html','cenaze-dersleri.html')").fetchone()==(2,)
    assert db.execute("SELECT count(*) FROM sources WHERE kind='Yaşam ve bakım'").fetchone()==(8,)
    assert db.execute("SELECT count(*) FROM archive WHERE path IN ('ahiret-dersleri.html','guncel-fikih-dersleri.html')").fetchone()==(2,)
    assert db.execute("SELECT count(*) FROM sources WHERE kind='Güncel meseleler'").fetchone()==(9,)
    assert count('next_topics') == 0 and count('topics') == 418
    for suffix in ('0:1/tafsirs/16','18:22/tafsirs/999','18:22/tafsirs/91?x=1','18:22/tafsirs/16#x','18:22/tafsirs/091'):
        try:
            tafsir_key(urlsplit('https://quran.com/'+suffix))
        except ValueError:
            continue
        raise AssertionError('Ambiguous commentary address accepted: '+suffix)
    assert all(ar in body and tr in body for ar,tr,body in db.execute(
        'SELECT t.arabic,t.turkish,l.body FROM terms t JOIN lessons l ON l.id=t.lesson'))
    assert count('sources') == len(book['sources'])
    assert count('hadith_alias') == sum(len(x.get('also_numbered',[])) for x in book['sources']) >= 7
    for work, number, main_number in [('bukhari','3568','3567'), ('bukhari','5642','5641'), ('muslim','963b','963a')]:
        row = db.execute('SELECT source FROM hadith_alias WHERE id=?', (f'hadith:{work}:{number}',)).fetchone()
        assert row == (f'hadith:{work}:{main_number}',)
    assert db.execute("SELECT source FROM hadith_alias WHERE id='hadith:muslim:686'").fetchone()==('hadith:muslim:686a',)
    assert not db.execute("SELECT id FROM hadith_alias WHERE id='hadith:muslim:686b'").fetchall()
    assert not db.execute('SELECT id FROM hadith_alias INTERSECT SELECT source FROM hadith_index').fetchone()
    assert db.execute("SELECT source FROM hadith_alias WHERE id='hadith:bukhari:4454'").fetchone()==('hadith:bukhari:4452',)
    assert count('reference_review') == 7
    root = 'https://kuran.diyanet.gov.tr/kuran?'
    assert diyanet_tafsir_key(urlsplit(root+'sure=40&ayet=78&mode=tefsir')) == 'diyanet:kuran-yolu:40:78'
    assert diyanet_tafsir_key(urlsplit(root+'ayet=60&mode=tefsir&sure=2')) == 'diyanet:kuran-yolu:2:60'
    for query in ('sure=40&ayet=0','sure=040&ayet=78','sure=40&ayet=78&ayet=60','sure=40&sure=2&ayet=78',
                  'sure=40','sure=115&ayet=78','sure=40&ayet=78&extra=x','sure=40&ayet=78&mode=translation'):
        try:
            diyanet_tafsir_key(urlsplit(root+query+'&mode=tefsir'))
        except ValueError:
            continue
        raise AssertionError('Ambiguous passage accepted: '+query)
    assert db.execute("SELECT COUNT(DISTINCT collection) FROM hadith_index").fetchone()[0] >= 8
    assert db.execute("SELECT COUNT(*) FROM hadith_index WHERE concordance='Niyet hadisi'").fetchone() == (8,)
    assert db.execute("SELECT COUNT(*) FROM source_grading WHERE source='hadith:tirmidhi:1647'").fetchone() == (2,)
    assert count('citations') == count('source_impact') == sum(len(x['refs']) for x in book['lessons'])
    assert not db.execute('SELECT id FROM sources EXCEPT SELECT source FROM citations').fetchall()
    assert not db.execute('SELECT id FROM lessons EXCEPT SELECT lesson FROM citations').fetchall()
    assert not db.execute('SELECT l.id FROM lessons l JOIN topics t ON l.topic=t.id WHERE t.area<>l.area OR l.title<>t.title').fetchall()
    assert ('IG-18-T001',) in db.execute("SELECT lesson FROM source_impact WHERE source='q:2:201'").fetchall()
    assert ('IG-06-T002',) in db.execute("SELECT id FROM search WHERE search MATCH 'Yemâme'").fetchall()
    assert db.execute('SELECT COUNT(*) FROM review_events').fetchone()[0] == 0
    # Test invalidation in an isolated transaction. No reviewer or decision survives.
    db.execute('SAVEPOINT stale_record')
    try:
        db.execute("INSERT INTO reviewers VALUES ('test','fixture','fixture')")
        db.execute("INSERT INTO review_events VALUES (1,'IG-18-T001','different-revision','scholarship','test','fixture','fixture','fixture')")
        assert count('review_queue') == len(book['lessons'])
        try:
            db.execute("INSERT INTO citations SELECT * FROM citations LIMIT 1")
        except sqlite3.IntegrityError:
            pass
        else:
            raise AssertionError('Duplicate citation accepted')
    finally:
        db.execute('ROLLBACK TO stale_record')
        db.execute('RELEASE stale_record')
    assert count('reviewers') == count('review_events') == 0
    for name, expected, data in db.execute('SELECT path,digest,data FROM archive'):
        assert Path(name).name == name and name not in ('.','..')
        path = directory / name
        path.write_bytes(data)
        restored = path.read_bytes()
        assert sha256(restored).hexdigest() == expected and restored == (SITE/name).read_bytes()
    print('Restored', count('archive'), 'lesson assets and', count('original_links'),
          'original links. Distinct citations:', count('citations'), 'drafts:', count('lessons'),
          'outline only:',db.execute("SELECT COUNT(*) FROM curriculum_status WHERE material='outline'").fetchone()[0])


def check_citations():
    chapters = surah_index()
    valid = [
        ('q:112', 'Kur’ân 112'),
        ('q:2:183-185', 'Kur’ân 2:183–185'),
        ('q:2:286', 'Bakara 2/286'),
        ('tafsir:16:1:5', 'el-Müyesser · Fâtiha 1/5'),
        ('tafsir:91:40:78', 'Sa‘dî · Mü’min 40/78'),
        ('diyanet:kuran-yolu:40:78', 'Diyanet Kur’an Yolu · Mü’min 40/78'),
        ('hadith:muslim:8a', 'Sahîh-i Müslim 8a — Cibrîl hadisi'),
        ('hadith:bukhari:4452', 'Buhârî 4452–4454'),
        ('hadith:bukhari:3567', 'Buhârî 3567–3568'),
        ('hadith:bukhari:5641', 'Buhârî 5641–5642'),
        ('hadith:muslim:963a', 'Müslim 963a–963b'),
        ('hadith:malik:1/1', 'Muvatta’ · Namaz vakitleri 1/1'),
    ]
    for key, label in valid:
        check_locator(key, label, chapters)
    invalid = [
        ('q:112', 'Kur’ân 113'),
        ('q:115', 'Kur’ân 115'),
        ('q:1:7', 'Bakara 1/7'),
        ('q:1:8', 'Fâtiha 1/8'),
        ('q:2:0', 'Bakara 2/0'),
        ('q:2:01', 'Bakara 2/01'),
        ('q:2:183-185', 'Bakara 2/183'),
        ('q:2:183-185', 'Bakara 2/183–186'),
        ('q:2:185-183', 'Bakara 2/185-183'),
        ('q:2:285-287', 'Bakara 2/285-287'),
        ('tafsir:16:1:5', 'Sa‘dî · Fâtiha 1/5'),
        ('tafsir:91:1:5', 'Sa‘dî · Fâtiha 1/6'),
        ('tafsir:16:1:5', 'Fâtiha 1/5'),
        ('diyanet:kuran-yolu:40:78', 'Diyanet Kur’an Yolu · Mü’min 40/77'),
        ('diyanet:kuran-yolu:40:86', 'Diyanet Kur’an Yolu · Mü’min 40/86'),
        ('hadith:ibnmajah:224', 'İbn Mâce 225'),
        ('hadith:muslim:8a', 'Müslim 8'),
        ('hadith:muslim:8a', 'Müslim 8b'),
        ('hadith:muslim:963a', 'Müslim 963a–963c'),
        ('hadith:bukhari:3567', 'Buhârî 3567–3569'),
        ('hadith:bukhari:5641', 'Buhârî 5641–5643'),
        ('hadith:bukhari:8', 'Müslim 8'),
        ('hadith:bukhari:8', 'Buhârî 8–9'),
        ('hadith:bukhari:4452', 'Buhârî 4452–4453'),
        ('hadith:malik:1/1', 'Muvatta’ · Namaz vakitleri 1/2'),
    ]
    for key, label in invalid:
        try:
            check_locator(key, label, chapters)
        except ValueError:
            continue
        raise AssertionError(f'Accepted {key} as {label}')
    repeated = """<a href="#topics">Nav</a><a href='https://sunnah.com/ibnmajah:224'>İbn Mâce 224</a>
        <a data-x="t" href="https://sunnah.com/ibnmajah:224">İbn Mâce <b>225</b></a>
        <a href="https://example.org/?a=1&amp;b=2">A &amp; B</a>"""
    assert lesson_links(repeated) == [
        ('https://sunnah.com/ibnmajah:224', 'İbn Mâce 224'),
        ('https://sunnah.com/ibnmajah:224', 'İbn Mâce 225'),
        ('https://example.org/?a=1&b=2', 'A & B'),
    ]
    bad_html = [
        '<a href="http://quran.com/1">X</a>', '<a href="//quran.com/1">X</a>',
        '<a href="https://quran.com/1" href="https://quran.com/2">X</a>',
        '<a href="https://quran.com/1"></a>', '<a href="https://quran.com/1">X',
        '<a href="https://quran.com/1"><a href="#x">X</a></a>',
    ]
    for fragment in bad_html:
        try:
            lesson_links(fragment)
        except ValueError:
            continue
        raise AssertionError('Invalid source anchor accepted: ' + fragment)
    print(f'Citation tests: {len(valid)} valid pairs, {len(invalid)} mismatches, '
          f'{len(bad_html)} invalid anchors, 1 repeated-link fixture')


def main():
    check_citations()
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--export',type=Path)
    target = parser.parse_args().export
    if target and (target.exists() or SITE.resolve() in target.resolve().parents):
        parser.error('Use an unused private path outside site/')
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        with closing(sqlite3.connect(folder/'draft.sqlite')) as db, closing(sqlite3.connect(folder/'backup.sqlite')) as backup:
            book = fill(db)
            db.backup(backup)
        with closing(sqlite3.connect(folder/'backup.sqlite')) as backup, closing(sqlite3.connect(folder/'restored.sqlite')) as restored:
            backup.backup(restored)
            verify(restored, book, folder)
        if target:
            with target.open('xb') as out:
                out.write((folder/'restored.sqlite').read_bytes())


if __name__ == '__main__':
    main()
