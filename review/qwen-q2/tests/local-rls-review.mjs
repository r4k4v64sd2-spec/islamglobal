import { PGlite } from '@electric-sql/pglite';
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
const a='00000000-0000-4000-8000-000000000001',b='00000000-0000-4000-8000-000000000002',r='00000000-0000-4000-8000-000000000010',priv='00000000-0000-4000-8000-000000000011',m='00000000-0000-4000-8000-000000000020';
async function setup(which){
 const db=new PGlite(); await db.waitReady;
 await db.exec("create role anon; create role authenticated; create schema auth; create table auth.users(id uuid primary key); create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid $$; grant usage on schema auth to anon, authenticated; grant execute on function auth.uid() to anon, authenticated;");
 for (const f of ['0001_schema.sql','0002_rls.sql']) await db.exec(await fs.readFile((which==='original'?process.env.Q2_ORIGINAL_DIR:process.env.Q2_REVIEW_DIR)+'/db/'+f,'utf8'));
 await db.exec("insert into auth.users values ('"+a+"'),('"+b+"'); insert into public.ummet_profiles(id,display_name,contact_private) values ('"+a+"','A','{}'),('"+b+"','B','{\"private\":\"synthetic\"}'); insert into public.ummet_rooms(id,slug,kind,anon_read) values ('"+r+"','public','public',true),('"+priv+"','private','private',false); insert into public.ummet_members(room_id,user_id,role) values ('"+r+"','"+a+"','member'),('"+r+"','"+b+"','member'),('"+priv+"','"+b+"','owner'); insert into public.ummet_messages(id,room_id,author_id,original_body,original_iso,current_body,idempotency_key,held_for_review,deleted_at) values ('"+m+"','"+r+"','"+b+"','private test body','eng','private test body','k',true,now());");
 return db;
}
async function act(db,role,uid,sql){
 await db.exec("reset role; select set_config('request.jwt.claim.sub','"+uid+"',false); set role "+role);
 try { const x=await db.query(sql);return {ok:true,rows:x.rows}; } catch(e){return {ok:false,code:e.code,message:e.message};} finally {await db.exec("reset role");}
}
if(!process.env.Q2_ORIGINAL_DIR || !process.env.Q2_REVIEW_DIR) throw new Error('Set isolated fixture paths');
const original=await setup('original');const secure=await setup('reviewed');
const queries=[
 ['authenticated profile private column','authenticated',a,"select contact_private from public.ummet_profiles where id='"+b+"'"],
 ['authenticated held/deleted message','authenticated',a,"select original_body from public.ummet_messages where id='"+m+"'"],
 ['anon held/deleted message','anon','',"select original_body from public.ummet_messages where id='"+m+"'"],
 ['private room self-join','authenticated',a,"insert into public.ummet_members(room_id,user_id) values ('"+priv+"','"+a+"') returning role"],
 ['anonymous room read','anon','',"select id from public.ummet_rooms where id='"+r+"'"],
 ['client update profile','authenticated',a,"update public.ummet_profiles set age_band='adult' where id='"+a+"' returning id"],
 ['client report','authenticated',a,"insert into public.ummet_reports(room_id,message_id,reporter_id,category) values ('"+r+"','"+m+"','"+a+"','spam') returning id"],
 ['client translation','authenticated',a,"select * from public.ummet_translations"]
]; const results=[];
for(const [name,role,uid,sql] of queries){const before=await act(original,role,uid,sql),after=await act(secure,role,uid,sql);assert.equal(after.ok,false,name);results.push({name,original:before,reviewed:after});}
await original.close();await secure.close();await fs.writeFile(process.env.Q2_REVIEW_DIR+'/tests/local-rls-results.json',JSON.stringify({scope:'isolated PGlite synthetic fixtures, not live Supabase',cases:results,reviewedDenied:results.length,productionReady:false},null,2)+'\n');console.log(JSON.stringify(results,null,2));console.log('PASS: '+results.length+' client-access attempts denied in quarantined review migration');
