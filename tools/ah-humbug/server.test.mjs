import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,mkdir,writeFile,readFile,readdir,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {spawn} from 'node:child_process';
import {once} from 'node:events';

test('prompt persistence, conflict protection, original clip upload and byte ranges',async()=>{
 const root=await mkdtemp(path.join(tmpdir(),'humbug-test-'));
 await mkdir(path.join(root,'collaboration'));await mkdir(path.join(root,'status'));
 await writeFile(path.join(root,'collaboration/prompts.json'),JSON.stringify({anchors:{A01:{path:'refs/A01-v01.jpg'}},shots:{s01:{setup:'Use A01',prompt:'Full test motion prompt'}}}));
 await writeFile(path.join(root,'status/index.html'),'<style>body{color:black}</style><section class="scene" id="scene-s01"><p>Anchor</p></section>');
 const child=spawn(process.execPath,['tools/ah-humbug/server.mjs',root,'4320'],{stdio:['ignore','pipe','pipe']});
 try{
  await Promise.race([once(child.stdout,'data'),new Promise((_,reject)=>{const t=setTimeout(()=>reject(Error('server timeout')),5000);t.unref();})]);
  const base='http://127.0.0.1:4320';const html=await fetch(base).then(r=>r.text());assert.ok(html.includes('Full test motion prompt'));assert.ok(html.includes('/collaboration.js'));assert.ok(html.includes('/collaboration.css'));const token=JSON.parse(html.match(/window.COLLAB_TOKEN=("[^"]+")/)[1]);
  const save=(body,auth=token)=>fetch(base+'/api/notes/A01',{method:'PUT',headers:{'Content-Type':'application/json','X-Collab-Token':auth},body:JSON.stringify(body)});
  assert.equal((await save({prompt:'not allowed',details:'',revision:null},'wrong')).status,403);
  let response=await save({prompt:'Exact prompt\nwith changes',details:'Unknown seed',revision:null});assert.equal(response.status,200);const record=await response.json();
  const loaded=await fetch(base+'/api/project').then(r=>r.json());assert.equal(loaded.saved.A01.prompt,'Exact prompt\nwith changes');
  assert.equal((await save({prompt:'stale',details:'',revision:null})).status,409);
  response=await save({prompt:'Second version',details:'',revision:record.revision});assert.equal(response.status,200);
  assert.equal((await readdir(path.join(root,'collaboration/history'))).length,1);
  assert.equal(JSON.parse(await readFile(path.join(root,'collaboration/A01.json'))).prompt,'Second version');
  await mkdir(path.join(root,'final/v4-4k'),{recursive:true});await writeFile(path.join(root,'final/v4-4k/film.mp4'),'4k-fixture');
  assert.equal((await fetch(base+'/media/final/v4-4k/film.mp4')).status,200);
  assert.equal((await fetch(base+'/media/final/v4-other/film.mp4')).status,404);
  const bytes=Buffer.from('0123456789');response=await fetch(base+'/api/clips/s01',{method:'PUT',headers:{'X-Collab-Token':token,'X-Filename':'test.mp4'},body:bytes});assert.equal(response.status,201);const clip=await response.json();
  response=await fetch(base+clip.url,{headers:{Range:'bytes=2-5'}});assert.equal(response.status,206);assert.equal(response.headers.get('content-range'),'bytes 2-5/10');assert.equal(await response.text(),'2345');
  assert.equal((await fetch(base+clip.url,{headers:{Range:'bytes=20-30'}})).status,416);
  assert.deepEqual(Buffer.from(await fetch(base+clip.url).then(r=>r.arrayBuffer())),bytes);
  assert.equal((await fetch(base+'/media/collaboration/A01.json')).status,404);
 }finally{child.kill();await once(child,'exit');await rm(root,{recursive:true,force:true});}
});
