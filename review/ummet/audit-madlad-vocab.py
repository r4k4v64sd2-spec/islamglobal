from pathlib import Path
import hashlib,re,json
# SentencePiece ModelProto schema: field 1 repeated SentencePiece, nested field 1 UTF-8 piece.
def varint(b,p):
 v=0
 for i in range(10):
  if p>=len(b):raise ValueError('truncated varint')
  x=b[p];p+=1;v|=(x&127)<<(7*i)
  if x<128:return v,p
 raise ValueError('oversized varint')
def fields(b):
 p=0
 while p<len(b):
  tag,p=varint(b,p);n,w=tag>>3,tag&7
  if not n:raise ValueError('invalid field')
  if w==0:v,p=varint(b,p)
  elif w in (1,5):
   k=8 if w==1 else 4
   if p+k>len(b):raise ValueError('truncated fixed')
   v=b[p:p+k];p+=k
  elif w==2:
   k,p=varint(b,p)
   if k>len(b)-p:raise ValueError('truncated bytes')
   v=b[p:p+k];p+=k
  else:raise ValueError(f'unsupported wire {w}')
  yield n,w,v
def vocab_tokens(b):
 result=[]
 for n,w,v in fields(b):
  if n==1 and w==2:
   z=[x.decode('utf8') for i,j,x in fields(v) if i==1 and j==2]
   if len(z)!=1:raise ValueError('invalid piece')
   result.append(z[0])
 return result
if __name__=='__main__':
 raw=Path('spiece.model').read_bytes()
 v=vocab_tokens(raw)
 tok=[x[2:-1] for x in v if re.fullmatch(r'<2[a-zA-Z0-9-]+>',x)]
 print('size',len(raw),'sha256',hashlib.sha256(raw).hexdigest(),'pieces',len(v),'target tokens',len(tok), 'unique',len(set(tok)))
 print(tok[:60],tok[-30:])
 Path('tokens.json').write_text(json.dumps(tok,ensure_ascii=False,indent=2)+'\n')
