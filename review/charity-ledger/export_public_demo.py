"""From an authenticated-in-production, synthetic-only journal fixture, emit a redacted public DEMO report.
Offline CLI. Never reads a bank, uploads a document, accepts real IDs or executes a payment.
"""
import argparse,json,os,tempfile
from pathlib import Path
from restricted_funds import replay

def export(source,destination):
 source=Path(source);destination=Path(destination)
 if source.resolve()==destination.resolve():raise ValueError('Refusing to overwrite source journal')
 rows=json.loads(source.read_text(encoding='utf-8'))
 if not isinstance(rows,list):raise ValueError('Expected journal row list')
 report=replay(rows).public_demo_report()
 if not destination.parent.is_dir():raise ValueError('Destination directory must exist')
 fd,tmp=tempfile.mkstemp(prefix='.ig-public-demo-',dir=destination.parent)
 try:
  with os.fdopen(fd,'w',encoding='utf-8') as f:
   json.dump(report,f,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
  os.replace(tmp,destination)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('private_synthetic_journal');p.add_argument('public_demo_json');a=p.parse_args();export(a.private_synthetic_journal,a.public_demo_json)
