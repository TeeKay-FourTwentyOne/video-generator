/** One bounded ElevenLabs music take for Reorg; reservation and snapshot precede the POST.
 *  usage: node tools/reorg/music.mjs WORKSPACE TAKE_NAME   (paid; needs active authorization) */
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { reserveSpend, reconcileSpend } from '../../mcp/video-generator/dist/production/ledger.js';
import { saveGenerationSnapshot } from '../production/generation-snapshot.mjs';

const root = path.resolve(process.argv[2] ?? ''), take = process.argv[3];
if (!process.argv[2] || !/^[a-z0-9-]+$/.test(take ?? '')) throw new Error('usage: music.mjs WORKSPACE TAKE_NAME');
const prompts = JSON.parse(fs.readFileSync(path.join(root, 'prompts', 'music.json'), 'utf8'));
const prompt = prompts[take];
if (!prompt) throw new Error('No prompt for take ' + take);
const budget = path.join(root, 'budget.json'), out = path.join(root, 'audio', 'eleven-music');
fs.mkdirSync(out, { recursive: true });
const sha = b => createHash('sha256').update(b).digest('hex');
const url = 'https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192';
const body = typeof prompt === 'string' ? { prompt, music_length_ms: 30000, model_id: 'music_v1' } : { composition_plan: prompt, model_id: 'music_v1' };
const id = `eleven-music-${take}`, fingerprint = sha(JSON.stringify({ url, body }));
const receipt = path.join(out, take + '.response.json'), journal = path.join(out, take + '.submission.json');
if (fs.existsSync(receipt)) { console.log('already saved'); process.exit(0); }
if (fs.existsSync(journal)) throw new Error('A submission may exist; recover from provider history before retrying');
const reserveUsd = Number(process.env.REORG_MUSIC_RESERVE_USD);
if (!(reserveUsd > 0)) throw new Error('Set REORG_MUSIC_RESERVE_USD to the per-take reservation from the active authorization');
reserveSpend(budget, { id, category: 'audio', usd: reserveUsd, fingerprint, note: 'One 30 s ElevenLabs music take; conservative reservation.' });
saveGenerationSnapshot(budget, { provider: 'ElevenLabs', requestId: id, fingerprint, prompt: typeof prompt === 'string' ? prompt : JSON.stringify(prompt), requestedModel: 'music_v1', model: 'music_v1', seed: null,
  parameters: { music_length_ms: typeof prompt === 'string' ? 30000 : prompt.sections.reduce((a, s) => a + s.duration_ms, 0), output_format: 'mp3_44100_192' }, sources: [], api: { endpoint: url, version: 'v1' } });
fs.writeFileSync(journal, JSON.stringify({ requestId: id, submittedAt: new Date().toISOString(), fingerprint, status: 'submitting' }, null, 2) + '\n', { flag: 'wx' });
const key = JSON.parse(fs.readFileSync('data/config.json', 'utf8')).elevenLabsKey;
const response = await fetch(url, { method: 'POST', headers: { 'xi-api-key': key, 'Content-Type': 'application/json' }, body: JSON.stringify(body), signal: AbortSignal.timeout(300000) });
const headers = Object.fromEntries([...response.headers.entries()].filter(([k]) => /request-id|cost|credit|song-id|content-type/.test(k)));
const bytes = Buffer.from(await response.arrayBuffer());
if (!response.ok) {
  fs.writeFileSync(path.join(out, take + '.error.json'), JSON.stringify({ status: response.status, headers, body: bytes.toString().slice(0, 2000) }, null, 2) + '\n');
  throw new Error('Provider returned ' + response.status + '; reservation retained');
}
fs.writeFileSync(path.join(out, take + '.mp3'), bytes, { flag: 'wx' });
fs.writeFileSync(receipt, JSON.stringify({ requestId: id, status: 'completed', headers, model: 'music_v1', file: take + '.mp3', sha256: sha(bytes), bytes: bytes.length,
  costBasis: 'No per-request charge reported; the reservation stands as an upper bound until usage is checked.', invoiceConfirmed: false }, null, 2) + '\n', { flag: 'wx' });
console.log(JSON.stringify({ take, bytes: bytes.length, headers }));
