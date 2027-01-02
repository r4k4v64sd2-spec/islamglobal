import {McpServer} from '@modelcontextprotocol/sdk/server/mcp.js';
import {WebStandardStreamableHTTPServerTransport} from '@modelcontextprotocol/sdk/server/webStandardStreamableHttp.js';
import {z} from 'zod';
import records from './records.generated.json';
const docs=new Map(records.map(d=>[d.id,d]));
const norm=s=>s.toLowerCase().replaceAll('ı','i').replaceAll('ß','ss').normalize('NFKD').replace(/\p{M}/gu,'');
const split=s=>new Set(norm(s).match(/[\p{L}\p{N}]+/gu)||[]);
const read={readOnlyHint:true,destructiveHint:false,idempotentHint:true,openWorldHint:false};
export function searchRecords(query){
  const q=norm(query.trim()), qt=split(q), found=[];
  if(!q||q.length>160)return [];
  for(const d of records){
    let score=0;
    for(const {normalized:a,tokens:at} of d.aliases){
      if(q===a)score=Math.max(score,120+a.length);
      else if(d.metadata.kind==='language_status'&&/^[a-z]{2,3}(?:-[a-z0-9]{2,8})*$/.test(a)){
        if(new RegExp('(?<![\\p{L}\\p{N}_-])iso '+a+'(?![\\p{L}\\p{N}_-])','u').test(q))score=Math.max(score,110+a.length);
      } else if(at.length&&at.every(t=>t.length>=3&&qt.has(t)))score=Math.max(score,60+at.length*5+a.length+(d.metadata.kind==='language_status'?30:0));
      else if(a.length>=4&&q.includes(a)&&/[^\x00-\x7F]/.test(a))score=Math.max(score,30+a.length);
    }
    if(score)found.push([score,d]);
  }
  return found.sort((a,b)=>b[0]-a[0]||(a[1].id<b[1].id?-1:1)).slice(0,12).map(([,d])=>({id:d.id,title:d.title,url:d.url}));
}
export function fetchRecord(id){
  const d=docs.get(id);
  if(!d||! /^(language-[a-z]{3}|project-overview|language-overview|review-gates|device-preparation)$/.test(id))throw new Error('Unknown public source record ID. Use search first.');
  const {title,text,url,metadata}=d;return {id,title,text,url,metadata};
}
function result(data){return {structuredContent:data,content:[{type:'text',text:JSON.stringify(data)}]};}
function makeServer(){
  const server=new McpServer({name:'ISLAMGLOBAL Source Status',version:'0.2.1',websiteUrl:'https://islamglobal.pages.dev'},{instructions:'Public initial-wave source research status only; not a worldwide language count. Not Quran translation, religious ruling, scholarly approval or permission. Cite returned canonical status URL. Search then fetch.'});
  const item=z.object({id:z.string(),title:z.string(),url:z.string().url()});
  server.registerTool('search',{title:'Search public source status',description:'Search public language-source and project-preparation records. Not a religious answer service.',inputSchema:{query:z.string().min(1).max(160)},outputSchema:{results:z.array(item)},annotations:read},({query})=>result({results:searchRecords(query)}));
  server.registerTool('fetch',{title:'Fetch public source status',description:'Fetch one stable public status record by ID from search. Never fetch arbitrary URLs.',inputSchema:{id:z.string().min(1).max(64)},outputSchema:{id:z.string(),title:z.string(),text:z.string(),url:z.string().url(),metadata:z.record(z.string(),z.unknown())},annotations:read},({id})=>result(fetchRecord(id)));
  return server;
}
function response(body,status=200,headers={}){
  return new Response(body,{status,headers:{'Content-Type':'text/plain; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer',...headers}});
}
export default {async fetch(request,env){
  const url=new URL(request.url);
  const host=request.headers.get('host');
  // A deployment is deliberately inert until the operator sets its exact canonical HTTPS host.
  const canonical=env?.MCP_CANONICAL_HOST;
  if(!canonical||url.protocol!=='https:'||url.host!==canonical||(host&&host!==canonical))return response('Host not allowed',403);
  const origin=request.headers.get('origin');
  if(origin!==null&&origin!==url.origin)return response('Origin not allowed',403);
  if(url.search)return response('Queries not accepted',400);
  if(url.pathname==='/.well-known/openai-apps-challenge'){
    if(request.method!=='GET')return response('Method not allowed',405);
    // No invented challenge. Exact portal-provided value only.
    return env.OPENAI_APPS_CHALLENGE?response(env.OPENAI_APPS_CHALLENGE):response('Not configured',404);
  }
  if(url.pathname==='/health'&&request.method==='GET')return response(JSON.stringify({status:'ok',scope:'public_research_metadata_only',records:docs.size,source_sha256:records[0].metadata.source_snapshot_sha256}),200,{'Content-Type':'application/json'});
  if(url.pathname!=='/mcp')return response('Not found',404);
  if(request.method!=='POST')return response('Method not allowed',405,{'Allow':'POST'});
  const server=makeServer();
  const transport=new WebStandardStreamableHTTPServerTransport({enableJsonResponse:true,maxRequestBodySize:16384});
  await server.connect(transport);
  try{
    const r=await transport.handleRequest(request);
    const headers=new Headers(r.headers);headers.set('Cache-Control','no-store');headers.set('X-Content-Type-Options','nosniff');headers.set('Referrer-Policy','no-referrer');
    return new Response(r.body,{status:r.status,statusText:r.statusText,headers});
  }finally{await server.close();}
}};
