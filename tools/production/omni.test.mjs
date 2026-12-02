import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { createLedger, readLedger, updateSpend, budgetSummary } from '../../mcp/video-generator/dist/production/ledger.js';
import { OMNI_MODEL, qualifyOmni, prepareOmniMedia, omniUsageCost } from '../../mcp/video-generator/dist/production/omni-spec.js';
import { createOmniClient, prepareOmniRequest, interpretOmniInteraction, downloadOmniVideo,
  omniPollReceipt, verifyOmniOutput } from '../../mcp/video-generator/dist/clients/omni.js';
import { main as filmMain, hashFile, readJson, videoProvider } from './film.mjs';

const id = 'v1_fixture_1', id2 = 'v1_fixture_2', credential = 'synthetic-omni-credential';
const base = { provider: 'google-omni', model: OMNI_MODEL, prompt: 'A lamp comes on.',
  durationSeconds: 3, aspectRatio: '16:9', resolution: '720p', seed: 0 };
const json = (value, status = 200) => new Response(JSON.stringify(value), { status });
const usage = { total_input_tokens: 150, total_output_tokens: 17376, total_thought_tokens: 453, total_tokens: 17979,
  output_tokens_by_modality: [{ modality: 'video', tokens: 17376 }] };
function interaction(status = 'completed', bytes = Buffer.from('synthetic-mp4'), extra = {}) {
  return { id, model: OMNI_MODEL, status, created: new Date().toISOString(), usage,
    steps: [{ type: 'user_input', content: [{ type: 'video', data: 'ignored-input', mime_type: 'video/mp4' }] },
      { type: 'model_output', content: [{ type: 'video', data: bytes.toString('base64'), mime_type: 'video/mp4' }] }], ...extra };
}
function fixture(t, limit = 10) {
  fs.mkdirSync('data/workspace', { recursive: true });
  const root = fs.mkdtempSync(path.resolve('data/workspace/omni-test-'));
  t.after(() => fs.rmSync(root, { force: true, recursive: true }));
  for (const d of ['refs', 'prompts', 'clips', 'operations']) fs.mkdirSync(path.join(root, d));
  const budgetFile = path.join(root, 'budget.json');
  createLedger(budgetFile, limit, 'Synthetic offline test allocation');
  const request = { ...base, budgetFile, requestId: 'S01-v1' };
  const plan = { schemaVersion: 1, title: 'Omni fixture', width: 1280, height: 720, fps: 24,
    shots: [{ id: 'S01', beat: 'A lamp comes on', frames: 72, requestId: request.requestId, request: { ...base } }] };
  const savePlan = () => fs.writeFileSync(path.join(root, 'film.json'), JSON.stringify(plan));
  savePlan();
  return { root, budgetFile, request, plan, savePlan, catalogRoot: path.join(root, 'catalog-fixture') };
}
function transport(handler, authenticate) {
  const calls = [], authCalls = [];
  const client = createOmniClient({ authenticate: async () => {
    authCalls.push(true); return authenticate ? authenticate() : { projectId: 'fixture-project', accessToken: credential };
  }, fetch: async (url, options) => {
    calls.push({ url: String(url), options }); return handler(String(url), options);
  } });
  return { client, calls, authCalls };
}
function media(root) {
  const video = path.join(root, 'refs/source.mp4'), image = path.join(root, 'refs/start.png');
  execFileSync('ffmpeg', ['-v', 'error', '-f', 'lavfi', '-i', 'color=c=blue:s=1280x720:r=24:d=3',
    '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '3', '-c:v', 'libx264', '-preset', 'ultrafast',
    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', '-movflags', '+faststart', video]);
  execFileSync('ffmpeg', ['-v', 'error', '-i', video, '-frames:v', '1', image]);
  return { video, image, bytes: fs.readFileSync(video) };
}
const main = (f, client, args) => filmMain(args, { catalogRoot: f.catalogRoot, omni: client });

test('Omni quotes full input history and a hard output bound, with strict mode controls', () => {
  const q = qualifyOmni(base);
  assert.equal(q.maxOutputTokens, 17376 + 8192);
  assert.equal(q.reservationMicros, 131072 * 1.5 + q.maxOutputTokens * 12);
  assert.ok(q.estimatedUsd > q.videoOutputEstimateUsd);
  assert.ok(qualifyOmni({ ...base, durationSeconds: 15 }).maxOutputTokens > 65536);
  assert.equal(qualifyOmni({ ...base, firstFramePath: 'frame.png' }).mode, 'image-to-video');
  assert.equal(qualifyOmni({ ...base, previousRequestId: 'S01-v1' }).mode, 'edit');
  assert.equal(videoProvider(base), 'google-omni');
  assert.equal(videoProvider({}), 'veo');
  for (const changes of [{ durationSeconds: 2 }, { durationSeconds: 16 }, { durationSeconds: 3.5 },
    { durationSeconds: NaN }, { durationSeconds: 11, firstFramePath: 'a.png', lastFramePath: 'b.png' },
    { lastFramePath: 'b.png' }, { referenceImagePaths: ['a.png'], firstFramePath: 'b.png' },
    { referenceImagePaths: Array(7).fill('a.png') }, { referenceImagePaths: 'a.png' }, { referenceVideoPaths: [null] },
    { durationSeconds: 15, referenceVideoPaths: ['a.mp4','b.mp4'] }, { referenceAudioPaths: [] },
    { sourceVideoPath: 's.mp4', referenceImagePaths: Array(3).fill('a.png') },
    { sourceVideoPath: 's.mp4', referenceVideoPaths: ['a.mp4'] }, { sourceVideoPath: 's.mp4', previousRequestId: 'parent' },
    { previousRequestId: '../parent' }, { sourceVideoPath: '' }, { firstFramePath: null },
    { generateAudio: false }, { resolution: '1080p' }, { resolution: '4k' }, { aspectRatio: '1:1' },
    { seed: -1 }, { seed: 4294967296 }, { model: 'gemini-omni-1.1-flash' }, { provider: 'veo' },
    { prompt: '' }, { prompt: 'a'.repeat(64001) }, { mode: 'extend' }, { negativePrompt: 'text' },
    { maxOutputTokens: 17376 }, { maxOutputTokens: 260641 }]) assert.throws(() => qualifyOmni({ ...base, ...changes }));
  assert.throws(() => videoProvider({ sourceVideoPath: 's.mp4' }), /Omni controls/);
});

test('Omni local media validation binds bytes and roles and rejects silent crops or disguised files', t => {
  const f = fixture(t), { image, video } = media(f.root);
  const p = prepareOmniRequest({ ...f.request, firstFramePath: image, lastFramePath: image });
  const body = JSON.parse(p.serializedBody);
  assert.equal(body.generation_config.video_config.task, 'image_to_video');
  assert.equal(body.generation_config.seed, 0);
  assert.equal(body.generation_config.max_output_tokens, p.quote.maxOutputTokens);
  assert.deepEqual(body.response_format, [{ type:'video', delivery:'inline', aspect_ratio:'16:9', resolution:'720p', duration:'3s' }]);
  assert.equal(body.background, true); assert.equal(body.store, true); assert.equal(body.stream, false);
  assert.equal(p.sources[0].sha256, hashFile(image)); assert.equal(p.sources[1].role, 'last_frame');
  assert.equal(body.input[0].text, base.prompt);
  assert.equal(body.input[2].data, fs.readFileSync(image).toString('base64'));
  const copy = path.join(f.root, 'refs/copy.png'); fs.copyFileSync(image, copy);
  assert.equal(prepareOmniRequest({ ...f.request, firstFramePath: copy, lastFramePath: copy }).fingerprint, p.fingerprint);
  assert.equal(prepareOmniRequest({ ...f.request, referenceImagePaths:[image], referenceVideoPaths:[video] }).quote.mode, 'reference-to-video');
  assert.equal(prepareOmniRequest({ ...f.request, sourceVideoPath:video }).quote.mode, 'edit');
  assert.throws(() => prepareOmniRequest({ ...f.request, firstFramePath:image, aspectRatio:'9:16' }), /aspect ratio/);
  assert.throws(() => prepareOmniRequest({ ...f.request, sourceVideoPath:video, durationSeconds:4 }), /duration/);
  fs.copyFileSync(video, copy);
  assert.throws(() => prepareOmniRequest({ ...f.request, firstFramePath:copy }), /encoding/);
  fs.writeFileSync(copy, Buffer.alloc(20_000_001));
  assert.throws(() => prepareOmniRequest({ ...f.request, firstFramePath:copy }), /too large/);
  assert.throws(() => prepareOmniMedia({ ...base, previousRequestId:'parent' }), /verified local parent/);
});

test('Omni refuses an exceeded budget before authentication, and freezes creation evidence before POST', async t => {
  const small = fixture(t, .01);
  const denied = transport(() => { throw new Error('Unexpected fetch'); });
  await assert.rejects(denied.client.submit(small.request), /Budget exceeded/);
  assert.equal(denied.calls.length, 0); assert.equal(denied.authCalls.length, 0);
  const f = fixture(t);
  const n = transport((_url, options) => {
    assert.equal(options.method, 'POST'); assert.equal(options.redirect, 'error');
    assert.equal(options.headers.Authorization, `Bearer ${credential}`);
    assert.equal(readLedger(f.budgetFile).entries[0].reservedMicros, qualifyOmni(base).reservationMicros);
    assert.equal(readJson(path.join(f.root,'operations/S01-v1.json')).status, 'reserved');
    return json({ id, debug:credential });
  }, () => {
    const snapshot = readJson(path.join(f.root,'operations/S01-v1.request.json'));
    assert.equal(snapshot.prompt, base.prompt); assert.equal(snapshot.seed, 0);
    assert.equal(snapshot.api.location, 'global'); assert.equal(snapshot.parameters.delivery, 'inline');
    return { projectId:'fixture-project', accessToken:credential };
  });
  await n.client.submit(f.request);
  const original = fs.readFileSync(path.join(f.root,'operations/S01-v1.request.json'),'utf8');
  assert.equal((await n.client.submit(f.request)).operationName, id);
  await assert.rejects(n.client.submit({ ...f.request, prompt:'Changed' }), /changed content/);
  updateSpend(f.budgetFile, f.request.requestId, { operationName:undefined, status:'uncertain' });
  await n.client.submit(f.request);
  assert.equal(n.calls.length,1); assert.equal(n.authCalls.length,1);
  assert.equal(fs.readFileSync(path.join(f.root,'operations/S01-v1.request.json'),'utf8'), original);
  assert.ok(!fs.readFileSync(path.join(f.root,'operations/S01-v1.json'),'utf8').includes(credential));
});

test('Omni failed and ambiguous submissions retain reservations and never retry', async t => {
  for (const [handler, status] of [[() => { throw new Error(credential); },'uncertain'],
    [() => json({ error:credential },503),'uncertain'], [() => json({ error:credential },400),'failed'],
    [() => json({ id:'../unsafe' }),'uncertain'], [() => new Response(credential),'uncertain']]) {
    const f = fixture(t), n = transport(handler);
    await assert.rejects(n.client.submit(f.request), e => !e.message.includes(credential));
    assert.equal(readLedger(f.budgetFile).entries[0].status,status);
    assert.equal(budgetSummary(readLedger(f.budgetFile)).committedUsd,qualifyOmni(base).estimatedUsd);
    await assert.rejects(n.client.submit(f.request),/already reserved/);
    assert.equal(n.calls.length,1);
  }
  const f = fixture(t), n = transport(() => { throw new Error('No fetch expected'); }, () => { throw new Error(credential); });
  await assert.rejects(n.client.submit(f.request), /authentication failed/);
  assert.equal(n.calls.length,0); assert.equal(readLedger(f.budgetFile).entries[0].status,'failed');
});

test('Omni concurrent submissions create only one provider interaction', async t => {
  const f = fixture(t); let release;
  const n = transport(() => new Promise(resolve => { release = () => resolve(json({ id })); }));
  const first = n.client.submit(f.request);
  await assert.rejects(n.client.submit(f.request), /already reserved/);
  release(); await first;
  assert.equal(n.calls.length,1);
});

test('Omni terminal-state decoding ignores input echoes and stops on unsafe output or unsupported continuation', () => {
  assert.equal(interpretOmniInteraction(interaction('in_progress'),id).done,false);
  for (const status of ['failed','cancelled','incomplete','requires_action','requires_continuation']) {
    const r=interpretOmniInteraction(interaction(status,undefined,{error:{message:credential}}),id);
    assert.equal(r.done,true); assert.ok(r.error); assert.ok(!r.error.includes(credential));
  }
  const r=interpretOmniInteraction(interaction(),id);
  assert.equal(r.video.bytes,Buffer.byteLength('synthetic-mp4'));
  assert.ok(!JSON.stringify(omniPollReceipt(r)).includes(r.video.data));
  for (const content of [[],[{type:'video',mime_type:'video/mp4',uri:'https://untrusted.example/output.mp4'}],
    [{type:'video',mime_type:'video/mp4',data:'not base64'}]]) {
    assert.ok(interpretOmniInteraction(interaction('completed',undefined,{steps:[{type:'model_output',content}]}),id).error);
  }
  assert.throws(()=>interpretOmniInteraction(interaction('unknown'),id),/mismatched/);
  assert.throws(()=>interpretOmniInteraction(interaction(),id2),/mismatched/);
  assert.throws(()=>interpretOmniInteraction(interaction('completed',undefined,{model:'other'}),id),/mismatched/);
});

test('Omni explicit recovery needs original evidence and uses GET only, including after plan changes', async t => {
  const f=fixture(t);
  const n=transport((_url,options)=> { if(options.method==='POST') throw new Error('Lost response'); return json(interaction('in_progress')); });
  await n.client.submit(f.request).catch(()=>{});
  await assert.rejects(n.client.recover(f.budgetFile,f.request.requestId,id,''),/evidence/);
  await assert.rejects(n.client.recover(f.budgetFile,f.request.requestId,'../unsafe','Matched'),/Invalid/);
  f.plan.shots[0].request={provider:'veo',promptFile:'removed.txt'}; f.savePlan();
  await main(f,n.client,['recover-omni',f.root,'S01',id,'Matched original prompt and timestamp in provider records']);
  assert.equal(readLedger(f.budgetFile).entries[0].operationName,id);
  assert.equal(n.calls.filter(c=>c.options.method==='POST').length,1);
  assert.equal((await n.client.poll(f.budgetFile,f.request.requestId)).done,false);
  fs.unlinkSync(path.join(f.root,'operations/S01-v1.request.json'));
  const count=n.calls.length;
  await assert.rejects(n.client.poll(f.budgetFile,f.request.requestId),/snapshot is missing/);
  assert.equal(n.calls.length,count);
});

test('Omni polling pins the Google project and handles expired state without creating a replacement', async t => {
  const f=fixture(t);
  const n=transport((_url,options)=>options.method==='POST'?json({id}):json({},404));
  await n.client.submit(f.request);
  const other=transport(()=>{throw new Error('Unexpected fetch');},()=>({projectId:'different-project',accessToken:credential}));
  await assert.rejects(other.client.poll(f.budgetFile,f.request.requestId),/different Google project/);
  assert.equal(other.calls.length,0);
  await assert.rejects(main(f,n.client,['poll',f.root,'S01','--wait=60']),/expired/);
  assert.equal(n.calls.length,2); assert.equal(readLedger(f.budgetFile).entries[0].status,'failed');
});

test('Omni video saving preserves originals, checks hashes, and verifies actual native format', async t => {
  const f=fixture(t), {bytes}=media(f.root), output=path.join(f.root,'clips/result.mp4');
  const result=interpretOmniInteraction(interaction('completed',bytes),id);
  await downloadOmniVideo(result,output);
  assert.equal(fs.statSync(output).mode & 0o777,0o600);
  verifyOmniOutput(output,base,result.video.sha256);
  await assert.rejects(downloadOmniVideo(result,output),/already exists/);
  assert.throws(()=>verifyOmniOutput(output,{...base,durationSeconds:8},result.video.sha256),/does not match/);
  assert.throws(()=>verifyOmniOutput(output,base,'0'.repeat(64)),/source changed/);
  await assert.rejects(downloadOmniVideo({...result,video:{...result.video,sha256:'0'.repeat(64)}},path.join(f.root,'clips/other.mp4')),/response hash/);
});

test('Omni CLI imports immutable snapshots, queues analysis, caches completed polling and reconciles real usage fields', async t => {
  const f=fixture(t), {bytes}=media(f.root);
  const n=transport((_url,options)=>options.method==='POST'?json({id}):json(interaction('completed',bytes)));
  assert.equal((await main(f,n.client,['plan',f.root])).videoQuoteUsd,qualifyOmni(base).estimatedUsd);
  assert.equal(n.calls.length,0);
  await main(f,n.client,['submit',f.root,'S01']);
  f.plan.shots[0].request={provider:'veo',promptFile:'prompts/removed.txt',firstFramePath:'refs/moved.png'}; f.savePlan();
  const result=await main(f,n.client,['poll',f.root,'S01']);
  assert.equal(result.status,'complete');
  const clip=readJson(path.join(f.catalogRoot,'catalog/clips',`${result.clipId}.json`));
  assert.equal(clip.generations[0].provider,'google-omni'); assert.equal(clip.generations[0].model,OMNI_MODEL);
  assert.equal(clip.generations[0].prompt,base.prompt); assert.equal(clip.generations[0].seed,0);
  assert.ok(!JSON.stringify(clip).includes(id)); assert.ok(!JSON.stringify(clip).includes('fixture-project'));
  const asset=readJson(path.join(f.root,'operations/S01-v1.asset.json'));
  assert.equal(asset.bytes,bytes.length);
  assert.ok(fs.readdirSync(path.join(f.catalogRoot,'data/clips/analysis/intake',result.clipId)).some(name=>name.endsWith('.json')));
  const count=n.calls.length;
  assert.equal((await main(f,n.client,['poll',f.root,'S01'])).status,'complete'); assert.equal(n.calls.length,count);
  const cost=await main(f,n.client,['reconcile-omni',f.root,'S01']);
  assert.equal(cost.usd,omniUsageCost(usage).usd); assert.equal(readLedger(f.budgetFile).entries[0].status,'reconciled');
  assert.equal((await main(f,n.client,['poll',f.root,'S01'])).status,'complete'); assert.equal(n.calls.length,count);
});

test('Omni conversational edits bind the parent take and reject expired or uncompleted parents', async t => {
  const f=fixture(t), {bytes}=media(f.root);
  const n=transport((_url,options)=>options.method==='POST'?json({id:JSON.parse(options.body).previous_interaction_id?id2:id}):json(interaction('completed',bytes)));
  const edit={...f.request,requestId:'S02-v1',previousRequestId:'S01-v1',prompt:'Change the wall to green.'};
  await assert.rejects(n.client.submit(edit),/reservation/);
  await n.client.submit(f.request);
  await assert.rejects(n.client.submit(edit),/record is missing/);
  await main(f,n.client,['poll',f.root,'S01']);
  const prepared=prepareOmniRequest(edit);
  assert.equal(JSON.parse(prepared.serializedBody).previous_interaction_id,id);
  assert.equal(prepared.sources[0].sha256,hashFile(path.join(f.root,'refs/source.mp4')));
  assert.equal(prepared.sources[0].role,'parent_video');
  await n.client.submit(edit);
  const snapshot=readJson(path.join(f.root,'operations/S02-v1.request.json'));
  assert.equal(snapshot.parameters.parent.interactionId,id); assert.equal(snapshot.parameters.mode,'edit');
  assert.equal(readLedger(f.budgetFile).entries.length,2);
  const afterExpiry=Date.now()+8*86400000;
  t.mock.method(Date,'now',()=>afterExpiry);
  const count=n.calls.length;
  assert.equal((await n.client.submit(edit)).operationName,id2);
  assert.equal(n.calls.length,count,'An existing edit remains recoverable after its parent expires');
  await assert.rejects(n.client.submit({...edit,requestId:'S03-v1'}),/expired/);
  assert.equal(readLedger(f.budgetFile).entries.length,2);
});

test('Omni usage reconciliation includes thinking, rejects missing or contradictory billing evidence', () => {
  assert.equal(omniUsageCost(usage).usd,(150*1.5+17376*12+453*9)/1e6);
  for(const bad of [{...usage,total_thought_tokens:undefined},{...usage,total_tokens:1},
    {...usage,output_tokens_by_modality:[{modality:'audio',tokens:17376}]},
    {...usage,output_tokens_by_modality:[{modality:'video',tokens:17376},{modality:'video',tokens:0}]},
    {...usage,total_input_tokens:-1}]) assert.throws(()=>omniUsageCost(bad));
});

test('Omni rejects operation symlinks, redirected requests and oversized provider responses without another POST', async t => {
  const f=fixture(t), target=path.join(f.root,'outside.json');
  fs.writeFileSync(target,'{}'); fs.symlinkSync(target,path.join(f.root,'operations/S01-v1.request.json'));
  const n=transport(()=>{throw new Error('Unexpected fetch');});
  await assert.rejects(n.client.submit(f.request),/symlinks/);
  assert.equal(n.calls.length,0); assert.equal(readLedger(f.budgetFile).entries.length,0);
  for(const handler of [()=>new Response(null,{status:302,headers:{location:'https://untrusted.example/request'}}),
    ()=>new Response('{}',{headers:{'content-length':'999999999'}})]) {
    const other=fixture(t), network=transport(handler);
    await assert.rejects(network.client.submit(other.request));
    await assert.rejects(network.client.submit(other.request),/already reserved/);
    assert.equal(network.calls.length,1);
    assert.equal(network.calls[0].options.redirect,'error');
    assert.equal(new URL(network.calls[0].url).host,'aiplatform.googleapis.com');
  }
});
