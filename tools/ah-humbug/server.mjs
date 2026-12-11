#!/usr/bin/env node
// Private local companion to the maintained production-status page.
import http from 'node:http';
import {readFile,writeFile,mkdir,readdir,stat,rename,lstat} from 'node:fs/promises';
import {createReadStream,createWriteStream} from 'node:fs';
import {pipeline} from 'node:stream/promises';
import {randomUUID,randomBytes,createHash} from 'node:crypto';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {byteRange} from '../production/review-server.mjs';
const here=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(process.argv[2]||'data/workspace/ah-humbug-v1');
const port=Number(process.argv[3]||4319), token=randomBytes(24).toString('hex');
const data=path.join(root,'collaboration');
await mkdir(path.join(data,'history'),{recursive:true});
await mkdir(path.join(root,'clips','flow-uploads'),{recursive:true});
const json=async f=>JSON.parse(await readFile(f,'utf8'));
const config=await json(path.join(data,'prompts.json'));
const valid=new Set([...Object.keys(config.anchors),...Object.keys(config.shots)]);
const revision=x=>createHash('sha256').update(x).digest('hex');
const pending=new Set();
async function notes(id){try {return await json(path.join(data,`${id}.json`));}catch(e){if(e.code!=='ENOENT')throw e;return {id,prompt:'',details:'',revision:null};}}
async function manifest(){
 const saved={};for(const id of valid)saved[id]=await notes(id);
 const clips={};for(const id of Object.keys(config.shots)){
  const dir=path.join(root,'clips','flow-uploads',id);
  try{clips[id]=(await readdir(dir)).filter(n=>/^[a-f0-9-]+\.(mp4|mov|webm)$/.test(n)).sort().map(n=>({name:n,url:`/media/clips/flow-uploads/${id}/${n}`}));}catch(e){if(e.code!=='ENOENT')throw e;clips[id]=[];}
 }
 for(const [id,shot] of Object.entries(config.shots))if(!clips[id]?.length&&shot.reuseShot)clips[id]=clips[shot.reuseShot]||[];
 return {...config,saved,clips};
}
const server=http.createServer(async(req,res)=>{
 const send=(code,body,type='application/json; charset=utf-8')=>{res.writeHead(code,{'Content-Type':type,'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY'});res.end(typeof body==='string'?body:JSON.stringify(body));};
 try{
  if(![`127.0.0.1:${port}`,`localhost:${port}`].includes(req.headers.host))return send(403,{error:'Local access only'});
  const url=new URL(req.url,`http://127.0.0.1:${port}`), name=decodeURIComponent(url.pathname);
  if(req.method==='GET'&&name==='/'){
   let html=await readFile(path.join(root,'status/index.html'),'utf8');
   const escape=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
   for(const [id,shot] of Object.entries(config.shots)){
    const start=html.indexOf(`id="scene-${id}"`),end=start<0?-1:html.indexOf('</section>',start);
    if(end<0)continue;
    const block=`<div class="collab static-motion"><h3>${escape(id.toUpperCase())} · Flow motion</h3><p>${escape(shot.setup)}</p>${shot.anchorPrompt?`<h4>Image anchor prompt</h4><pre>${escape(shot.anchorPrompt)}</pre>`:''}${shot.prompt?`<h4>Full motion prompt</h4><pre>${escape(shot.prompt)}</pre>`:'<p>Local title — no Flow generation required.</p>'}</div>`;
    html=html.slice(0,end)+block+html.slice(end);
   }
   // The maintained generator emits an HTML fragment without closing head/body tags.
   // Append resources explicitly; do not rely on replacing absent closing tags.
   html='<link rel="stylesheet" href="/collaboration.css">'+html+`<script>window.COLLAB_TOKEN=${JSON.stringify(token)};</script><script type="module" src="/collaboration.js"></script>`;
   return send(200,html,'text/html; charset=utf-8');
  }
  if(req.method==='GET'&&['/collaboration.js','/collaboration.css'].includes(name))return send(200,await readFile(path.join(here,name.slice(1)),'utf8'),name.endsWith('.js')?'text/javascript; charset=utf-8':'text/css; charset=utf-8');
  if(req.method==='GET'&&name==='/api/project')return send(200,await manifest());
  if(['GET','HEAD'].includes(req.method)&&name.startsWith('/media/')){
   const relative=name.slice(7);
   if(!/^final\/v[0-9]+(?:-4k)?\/film\.mp4$/.test(relative)&&!/^refs\/A0[1-7]-v01\.jpg$/.test(relative)&&!/^clips\/flow-uploads\/s(?:0[1-9]|10)\/[a-f0-9-]+\.(mp4|mov|webm)$/.test(relative))return send(404,{error:'Not found'});
   const file=path.join(root,relative),info=await lstat(file);if(!info.isFile()||info.isSymbolicLink())return send(404,{error:'Not found'});
   let range;if(req.headers.range){range=byteRange(req.headers.range,info.size);if(!range){res.writeHead(416,{'Content-Range':`bytes */${info.size}`});return res.end();}}
   const types={'.jpg':'image/jpeg','.mp4':'video/mp4','.mov':'video/quicktime','.webm':'video/webm'};
   const headers={'Content-Type':types[path.extname(file)],'Accept-Ranges':'bytes','Content-Length':range?range.end-range.start+1:info.size,'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'};
   if(range)headers['Content-Range']=`bytes ${range.start}-${range.end}/${info.size}`;
   res.writeHead(range?206:200,headers);if(req.method==='HEAD')return res.end();
   const stream=createReadStream(file,range||undefined);res.on('close',()=>stream.destroy());stream.on('error',()=>res.destroy());return stream.pipe(res);
  }
  if(req.method!=='PUT')return send(404,{error:'Not found'});
  if(req.headers['x-collab-token']!==token)return send(403,{error:'Reload the page before saving'});
  if(req.headers.origin&&req.headers.origin!==`http://${req.headers.host}`)return send(403,{error:'Origin mismatch'});
  const id=name.split('/').at(-1);
  if(!valid.has(id))return send(404,{error:'Unknown asset'});
  const length=Number(req.headers['content-length']);
  if(!Number.isSafeInteger(length)||length<1)return send(411,{error:'Content length required'});
  if(name.startsWith('/api/notes/')){
   if(length>262144)return send(413,{error:'Prompt too large'});
   if(pending.has(id))return send(409,{error:'Save in progress; try again'});
   pending.add(id);
   try{
    const chunks=[];let size=0;for await(const c of req){size+=c.length;if(size>262144)throw Error('Prompt too large');chunks.push(c);}
    const input=JSON.parse(Buffer.concat(chunks).toString());
    if(typeof input.prompt!=='string'||typeof input.details!=='string')return send(400,{error:'Invalid prompt fields'});
    const old=await notes(id);if(input.revision!==old.revision)return send(409,{error:'This record changed in another tab. Copy your text, then reload.'});
    const updatedAt=new Date().toISOString();
    const item={id,prompt:input.prompt,details:input.details,updatedAt,revision:revision(JSON.stringify([input.prompt,input.details,updatedAt]))};
    if(old.revision)await writeFile(path.join(data,'history',`${id}-${randomUUID()}.json`),JSON.stringify(old,null,2)+'\n',{flag:'wx'});
    const temp=path.join(data,`${id}-${randomUUID()}.tmp`);await writeFile(temp,JSON.stringify(item,null,2)+'\n',{flag:'wx'});await rename(temp,path.join(data,`${id}.json`));
    return send(200,item);
   }finally{pending.delete(id);}
  }
  if(name.startsWith('/api/clips/')&&/^s(?:0[1-9]|10)$/.test(id)){
   if(length>2*1024**3)return send(413,{error:'Clip limit is 2 GB'});
   const original=decodeURIComponent(req.headers['x-filename']||'');const ext=path.extname(original).toLowerCase();
   if(!['.mp4','.mov','.webm'].includes(ext))return send(400,{error:'Use MP4, MOV or WebM'});
   const dir=path.join(root,'clips','flow-uploads',id);await mkdir(dir,{recursive:true});const key=randomUUID();const temp=path.join(dir,key+'.partial');
   await pipeline(req,createWriteStream(temp,{flags:'wx'}));const info=await stat(temp);if(info.size!==length)throw Error('Incomplete upload');
   const final=key+ext;await rename(temp,path.join(dir,final));
   await writeFile(path.join(dir,key+'.json'),JSON.stringify({shot:id,originalFilename:original,receivedAt:new Date().toISOString(),bytes:length,status:'uploaded-unreviewed',file:final},null,2)+'\n',{flag:'wx'});
   return send(201,{url:`/media/clips/flow-uploads/${id}/${final}`,name:final});
  }
  return send(404,{error:'Not found'});
 }catch(e){if(!res.headersSent)send(e.code==='ENOENT'?404:500,{error:e.code==='ENOENT'?'Not found':'Request failed; existing saved records are preserved.'});else res.destroy();console.error(e.message);}
});
server.listen(port,'127.0.0.1',()=>console.log(`AAH! HUMBUG! planning page: http://127.0.0.1:${port}/`));
