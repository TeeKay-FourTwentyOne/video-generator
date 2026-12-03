/** Bounded one-attempt voice session; reservations and snapshots precede POST. */
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { reserveSpend, reconcileSpend } from '../../mcp/video-generator/dist/production/ledger.js';
import { saveGenerationSnapshot } from '../production/generation-snapshot.mjs';

const root=path.resolve(process.argv[2]);
if (!process.argv[2]) throw new Error('Workspace required');
const budget=path.join(root,'budget.json');
const out=path.join(root,'audio','eleven-v1');
fs.mkdirSync(out,{recursive:true});
const sha=b=>createHash('sha256').update(b).digest('hex');
const model='eleven_multilingual_v2';
const presenter='CwhRBWXzGAHq8TQ4Fs17';
const attendee='EXAVITQu4vr4xnSDxMaL';
const lines=[
  ['presenter-01',5.55,"Good morning. I'll keep this brief."],
  ['presenter-02',9.25,'The reporting structure is largely unchanged.'],
  ['presenter-03',14.65,'Revenue continues to move in the right direction.'],
  ['presenter-04',21.35,'And, for comparison,'],
  ['presenter-05',23.75,'the prior year actuals.'],
  ['presenter-06',31.75,'That brings us to questions.'],
  ['attendee-01',41.15,'Could you go back one?'],
  ['presenter-07',43.55,'Of course.']
];
const plan=lines.map(([id,start,text])=>{
  const voice=id.startsWith('attendee')?attendee:presenter;
  const settings={stability:.88,similarity_boost:.75,style:0,speed:1.04,use_speaker_boost:true};
  const body={text,model_id:model,voice_settings:settings,seed:421};
  const url=`https://api.elevenlabs.io/v1/text-to-speech/${voice}?output_format=mp3_44100_192`;
  return {id:`eleven-${id}-v1`,name:id,start,voice,body,url,fingerprint:sha(JSON.stringify({url,body}))};
});
fs.writeFileSync(path.join(out,'session-plan.json'),JSON.stringify({model,voiceDirection:'Presenter: meticulously ordinary internal update, conversational, mildly tired, no comic emphasis, oblivious. Attendee: polite practical question. Stable premade voices with high stability and zero style exaggeration.',plan},null,2)+'\n');
// Reserve the whole batch before submitting its first request.
for(const p of plan) reserveSpend(budget,{id:p.id,category:'audio',usd:.10,fingerprint:p.fingerprint,note:'One short ElevenLabs voice line; conservative reservation, usage to be reconciled.'});
for(const p of plan) {
  const receipt=path.join(out,p.name+'.response.json'),journal=path.join(out,p.name+'.submission.json');
  if(fs.existsSync(receipt)) {console.log(p.name+': already saved');continue;}
  if(fs.existsSync(journal)) throw new Error(p.name+': submission may exist; recover from provider history before retry');
  saveGenerationSnapshot(budget,{provider:'ElevenLabs',requestId:p.id,fingerprint:p.fingerprint,prompt:p.body.text,requestedModel:model,model,seed:421,parameters:{voice_id:p.voice,voice_settings:p.body.voice_settings,output_format:'mp3_44100_192'},sources:[],api:{endpoint:p.url,version:'v1'}});
  fs.writeFileSync(journal,JSON.stringify({requestId:p.id,submittedAt:new Date().toISOString(),fingerprint:p.fingerprint,status:'submitting'},null,2)+'\n',{flag:'wx'});
  const key=JSON.parse(fs.readFileSync('data/config.json','utf8')).elevenLabsKey;
  const response=await fetch(p.url,{method:'POST',headers:{'xi-api-key':key,'Content-Type':'application/json'},body:JSON.stringify(p.body),signal:AbortSignal.timeout(120000)});
  const headers=Object.fromEntries(['request-id','history-item-id','character-cost','content-type'].map(h=>[h,response.headers.get(h)]));
  const bytes=Buffer.from(await response.arrayBuffer());
  if(!response.ok) {
    fs.writeFileSync(path.join(out,p.name+'.error.json'),JSON.stringify({status:response.status,headers,body:bytes.toString()},null,2)+'\n');
    throw new Error(p.name+': provider returned '+response.status+'; reservation retained');
  }
  const file=path.join(out,p.name+'.mp3');fs.writeFileSync(file,bytes,{flag:'wx'});
  const characters=Number(headers['character-cost']||p.body.text.length);
  const estimatedUsd=characters*.08/1000;
  const evidence={requestId:p.id,status:'completed',headers,model,characters,characterBasis:headers['character-cost']?'provider-header':'input-length',file:path.basename(file),sha256:sha(bytes),estimatedUsd,rateBasis:'Public ElevenAPI list rate 0.08 USD per 1000 characters, checked 2026-12-03; subscription invoice charge is unknown.',invoiceConfirmed:false};
  fs.writeFileSync(receipt,JSON.stringify(evidence,null,2)+'\n',{flag:'wx'});
  reconcileSpend(budget,p.id,estimatedUsd,'Saved response and audio hash; public list-rate estimate, not invoice-confirmed.');
  console.log(JSON.stringify({line:p.name,characters,estimatedUsd,bytes:bytes.length}));
}
