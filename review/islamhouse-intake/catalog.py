"""Extract only provider catalogue metadata, never claim item-level rights or full coverage."""
import json,pathlib,re,hashlib
from html.parser import HTMLParser
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.a=None;self.links=[]
 def handle_starttag(self,t,attrs):
  if t=='a':self.a=[dict(attrs).get('href',''),[]]
 def handle_endtag(self,t):
  if t=='a' and self.a:
   self.links.append([self.a[0],' '.join(' '.join(self.a[1]).split())]);self.a=None
 def handle_data(self,t):
  if self.a:self.a[1].append(t)
def extract(raw,iso_data,targets):
 p=Parser();p.feed(raw.decode('utf-8'));mapping={}
 for r in iso_data:
  mapping[r['alpha_3']]=r['alpha_3']
  if 'alpha_2' in r:mapping[r['alpha_2']]=r['alpha_3']
 entries=[]
 for href,t in p.links:
  m=re.fullmatch(r'/([a-z]{2,3})/main/',href)
  if not m:continue
  c=m.group(1);n=re.fullmatch(re.escape(c)+r' (.*?) Titles\s*:\s*(\d+)',t)
  if not n:continue
  ident=mapping.get(c);reason=None
  if c=='bal':reason='Provider label/native mismatch (Balochi vs Bashkir); not mapped';ident=None
  if c=='ilp':reason='Provider-specific Maranao code; no exact ISO mapping, confirm edition';ident=None
  if ident is None and reason is None:reason='No exact ISO code mapping'
  entries.append({'provider_code':c,'provider_label':n.group(1),'provider_titles':int(n.group(2)),'iso_id':ident,'target':ident in targets,'mapping_note':reason,'catalog_url':'https://islamhouse.com'+href,'item_level_rights':'unverified','publishable':False})
 assert len(entries)==len({e['provider_code'] for e in entries})
 return entries
if __name__=='__main__':
 p=pathlib.Path('.');raw=(p/'home.html').read_bytes();iso=json.loads(pathlib.Path('/usr/share/iso-codes/json/iso_639-3.json').read_text())['639-3'];targets=set(json.loads(pathlib.Path('../ummet-db-review/language-ids.json').read_text()))
 entries=extract(raw,iso,targets);matched={e['iso_id'] for e in entries if e['target']}
 hadith=json.loads(pathlib.Path('../hadith-intake-review/batch2/manifest.json').read_text());h={x['iso_id'] for x in hadith['language_catalog']['entries'] if x['target']}
 result={'source':'https://islamhouse.com/en/','capture_date':'2027-01-01','html_sha256':hashlib.sha256(raw).hexdigest(),'provider_catalog_count':len(entries),'matched_target_identities':len(matched),'not_in_hadeethenc_target_catalog':sorted(matched-h),'target_without_exact_provider_code':sorted(targets-matched),'independently_approved_items':0,'entries':entries,'publishable':False}
 (p/'catalog.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print({k:v for k,v in result.items() if k!='entries'})
