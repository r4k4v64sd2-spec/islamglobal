"""Private ISLAMGLOBAL research snapshot. Run with --export PATH to keep a new SQLite copy outside site/."""
from argparse import ArgumentParser
from contextlib import closing
from hashlib import sha256
from html import unescape
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory
from build_lesson_catalog import SITE, build, doc, inventory

SCHEMA = """
PRAGMA user_version=1;
PRAGMA foreign_keys=ON;
CREATE TABLE areas(id INTEGER PRIMARY KEY, title TEXT NOT NULL, subject_group TEXT NOT NULL);
CREATE TABLE topics(id TEXT PRIMARY KEY, area INTEGER REFERENCES areas NOT NULL, ordinal INTEGER NOT NULL,
                    title TEXT NOT NULL, UNIQUE(area,ordinal));
CREATE TABLE lessons(id TEXT PRIMARY KEY, topic TEXT UNIQUE REFERENCES topics, area INTEGER REFERENCES areas,
                     title TEXT NOT NULL, question TEXT NOT NULL, url TEXT NOT NULL UNIQUE,
                     language TEXT NOT NULL, body TEXT NOT NULL, revision TEXT NOT NULL);
CREATE TABLE sources(id TEXT PRIMARY KEY, kind TEXT NOT NULL, label TEXT NOT NULL, url TEXT NOT NULL UNIQUE,
                     revision TEXT NOT NULL, external_edition TEXT, rights_evidence TEXT, verified_at TEXT);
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
         CASE WHEN l.id IS NULL THEN 'outline' ELSE 'draft' END AS material
  FROM topics t LEFT JOIN lessons l ON l.topic=t.id;
CREATE VIEW source_impact AS
  SELECT s.id AS source,s.label,l.id AS lesson,l.title,l.revision,l.url
  FROM citations c JOIN sources s ON c.source=s.id JOIN lessons l ON c.lesson=l.id;
CREATE VIEW review_queue AS
  SELECT l.id,l.revision,l.title,l.url,'pending' AS status
  FROM lessons l WHERE NOT EXISTS (
    SELECT 1 FROM review_events e WHERE e.lesson=l.id AND e.revision=l.revision AND e.discipline='scholarship'
  );
CREATE VIRTUAL TABLE search USING fts5(id UNINDEXED, title, question, body, tokenize='unicode61 remove_diacritics 2');
"""


def digest(text):
    return sha256(text.encode('utf-8')).hexdigest()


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
    files = {'curriculum.json', 'ders-katalogu.json', 'ders-metinleri.json', 'ders-okuma.css',
             'academy.js', 'academy.css', 'bilgi-bankasi.js', 'bilgi-bankasi.html'}
    revisions = {}
    for record in book['sources']:
        key = record['id']
        # Fingerprint the reference metadata only. No remote manuscript or edition is copied.
        rev = digest('\n'.join([key,record['kind'],record['label'],record['url']]))
        revisions[key] = rev
        db.execute('INSERT INTO sources VALUES (?,?,?,?,?,NULL,NULL,NULL)',
                   (key, record['kind'], record['label'], record['url'], rev))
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
        db.execute('INSERT INTO search VALUES (?,?,?,?)', (key, item['title'], item['question'], texts[key]))
        db.executemany('INSERT INTO citations VALUES (?,?,?)', [(key,x,n) for n,x in enumerate(sources,1)])
        links = re.findall(r'<a [^>]*href="(https://[^"]+)"[^>]*>([^<]+)</a>', raw[key])
        db.executemany('INSERT INTO original_links VALUES (?,?,?,?)',
                       [(key,n,unescape(label),unescape(url)) for n,(url,label) in enumerate(links,1)])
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
    assert count('sources') == len(book['sources'])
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


def main():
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
