"""Native PostgreSQL integration: only the runner-local, disposable Unix socket cluster."""
import json, os, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
socket=Path(os.environ.get("PGHOST",""))
if os.environ.get("IG_EPHEMERAL_TEST")!="1" or not socket.is_absolute() or not socket.is_dir() or not socket.name.startswith("igpg-"):
    raise SystemExit("Refusing non-ephemeral database target")
if os.environ.get("PGDATABASE")!="ig_review":
    raise SystemExit("Unexpected database target")
CMD=["psql","-X","-qAt","-v","ON_ERROR_STOP=1"]
def query(sql,role=None,ok=True):
    prefix=f"SET ROLE {role};" if role else ""
    a=subprocess.run(CMD+["-c",prefix+sql],text=True,capture_output=True,timeout=20)
    assert (a.returncode==0)==ok,(sql,a.stdout,a.stderr)
    return a.stdout.strip()
def spawn(sql,name):
    env=dict(os.environ,PGAPPNAME=name)
    return subprocess.Popen(CMD+["-c",sql],text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
def wait_lock(name):
    until=time.monotonic()+8
    while time.monotonic()<until:
        if query(f"SELECT count(*) FROM pg_stat_activity WHERE application_name='{name}' AND wait_event_type='Lock'")=="1":
            return
        time.sleep(.05)
    raise AssertionError("No observed concurrent lock wait: "+name)
def open_tx(sql):
    p=subprocess.Popen(CMD,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    p.stdin.write("BEGIN;"+sql+";SELECT 'LOCK_HELD';\n"); p.stdin.flush()
    for _ in range(20):
        line=p.stdout.readline()
        if line.strip()=="LOCK_HELD": break
        if not line: raise AssertionError(p.stderr.read())
    else: raise AssertionError("No transaction marker")
    return p
def commit(p):
    p.stdin.write("COMMIT;\n\\q\n");p.stdin.flush();p.stdin.close();assert p.wait(timeout=15)==0
def finish(p,ok):
    out,err=p.communicate(timeout=15);assert (p.returncode==0)==ok,(out,err);return out.strip()
def uid(n):return "00000000-0000-4000-8000-"+str(n).zfill(12)
A,B,C,D=map(uid,[1,2,3,4]);R,S=map(uid,[101,102]);SA,SB,SC,SD=map(uid,[201,202,203,204]);M=uid(301);M2=uid(302);CASE=uid(401)
def lit(s):return "'"+s+"'"
def post(m=M,a=A,s=SA,r=R):return f"SELECT ig_ummet_review.session_post_chat('{m}','{r}','{a}','{s}','tur','synthetic-native')"
def read(a=B,s=SB,r=R):return f"SELECT count(*) FROM ig_ummet_review.session_read_chat('{r}','{a}','{s}','ara',30)"
def delete(m=M,a=A,s=SA,r=R):return f"SELECT ig_ummet_review.session_delete_chat('{m}','{r}','{a}','{s}',1)"
query("CREATE ROLE anon NOLOGIN;CREATE ROLE authenticated NOLOGIN;")
for name in ["schema.sql","room-scope.sql","rate-guard.sql","session-guard.sql","chat-boundary.sql"]:
    subprocess.run(CMD+["-f",str(ROOT/name)],check=True,capture_output=True,text=True,timeout=20)
ids=json.loads((ROOT/"language-ids.json").read_text());assert len(ids)==len(set(ids))==181
query("INSERT INTO ig_ummet_review.language_registry VALUES "+",".join("("+lit(x)+")" for x in ids),"ig_ummet_owner")
query("INSERT INTO ig_ummet_review.actor_registry(id,role) VALUES "+",".join(f"('{x}','member')" for x in [A,B,C,D]),"ig_ummet_owner")
query(f"INSERT INTO ig_ummet_review.room(id) VALUES ('{R}'),('{S}')","ig_ummet_owner")
query("INSERT INTO ig_ummet_review.room_member(room_id,actor_id,room_role) VALUES "+",".join(f"('{r}','{a}','member')" for r,a in [(R,A),(R,B),(R,D),(S,C)]),"ig_ummet_owner")
query("INSERT INTO ig_ummet_review.session_registry(session_id,actor_id,expires_at) VALUES "+",".join(f"('{s}','{a}',clock_timestamp()+interval '1 hour')" for s,a in [(SA,A),(SB,B),(SC,C),(SD,D)]),"ig_ummet_owner")
backend="ig_ummet_backend"
count=0
def passed(s):
    global count
    count+=1;print("PASS native",s,flush=True)
assert query("SELECT current_setting('server_version_num')").isdigit()
assert query("SELECT count(*) FROM ig_ummet_review.language_registry","ig_ummet_owner")=="181"
passed("native server and all 181 identities")
assert query(post(),backend)=="1" and query(read(),backend)=="1"
passed("same-room read")
query(read(C,SC),backend,False);query(read(A,SB),backend,False)
passed("room and session isolation")
for role in ["anon","authenticated",backend]:query("SELECT body FROM ig_ummet_review.chat_message",role,False)
for role in ["anon","authenticated"]:query(read(),role,False)
passed("direct table and client RPC denial")
query(delete(a=B,s=SB),backend,False)
passed("non-author cannot delete")
# A deletion holds a row lock, an independent reader must await and recheck the tombstone.
tx=open_tx("SET ROLE ig_ummet_backend;"+delete())
reader=spawn("SET ROLE ig_ummet_backend;"+read(),"ig_delete_reader")
wait_lock("ig_delete_reader");commit(tx);assert finish(reader,True)=="0"
assert query(f"SELECT (body IS NULL)::text||':'||revision FROM ig_ummet_review.chat_message WHERE id='{M}'","ig_ummet_owner")=="true:2"
passed("concurrent delete vs reader rechecks tombstone")
assert query(post(M2),backend)=="1"
# Revocation in an independent transaction blocks a concurrent read, then rejects it.
tx=open_tx(f"SET ROLE ig_ummet_owner;UPDATE ig_ummet_review.session_registry SET revoked_at=clock_timestamp() WHERE session_id='{SB}'")
reader=spawn("SET ROLE ig_ummet_backend;"+read(),"ig_revoke_reader")
wait_lock("ig_revoke_reader");commit(tx);finish(reader,False)
passed("concurrent session revocation vs reader denied")
# Independent room membership revocation is also serialized.
tx=open_tx(f"SET ROLE ig_ummet_owner;UPDATE ig_ummet_review.room_member SET active=false WHERE room_id='{R}' AND actor_id='{D}'")
reader=spawn("SET ROLE ig_ummet_backend;"+read(D,SD),"ig_member_reader")
wait_lock("ig_member_reader");commit(tx);finish(reader,False)
passed("concurrent membership revocation vs reader denied")
assert query(f"SELECT translation_status FROM ig_ummet_review.session_read_chat('{R}','{A}','{SA}','ara',30)",backend)=="translation_blocked"
passed("no fabricated translation")
assert query("SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='ig_ummet_review' AND c.relkind='r' AND c.relrowsecurity AND c.relforcerowsecurity")=="10"
passed("all ten tables FORCE RLS")
print(f"NATIVE POSTGRESQL {count}/10 PASS; no production data or network translation",flush=True)
