import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { archiveWorkspace, verifyArchive, MANIFEST } from './archive.mjs';
import { planRetention, applyRetention, purgeRetention } from './archive-retention.mjs';

async function fixture(t, extraFiles = [], slug = 'example-v1') {
  const repo = await fs.realpath(await fs.mkdtemp(path.join(os.tmpdir(), 'film-retention-')));
  t.after(() => fs.rm(repo, { recursive: true, force: true }));
  const source = path.join(repo, 'data/workspace', slug);
  const root = path.join(repo, 'data/workspace-archive', slug);
  for (const dir of ['final/v1', 'final/v2-4k', 'sources', 'edit', 'refs', 'renders/cache', 'render/v1/frames', 'qa', 'audio', 'audio/mix-v3']) await fs.mkdir(path.join(source, dir), { recursive: true });
  const master = path.join(source, 'final/v2-4k/film.mp4');
  const r = spawnSync('ffmpeg', ['-v', 'error', '-f', 'lavfi', '-i', 'color=black:s=2160x3840:r=24',
    '-frames:v', '1', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', master]);
  assert.equal(r.status, 0, r.stderr?.toString());
  await fs.writeFile(path.join(source, 'final/v1/film.mp4'), 'superseded render');
  await fs.writeFile(path.join(source, 'final/v1/delivery.json'), '{"historical":true}');
  await fs.writeFile(path.join(source, 'edit/soundtrack-v1.wav'), 'derived mix');
  await fs.writeFile(path.join(source, 'edit/score.wav'), 'original music');
  await fs.writeFile(path.join(source, 'qa/temp-library-mix.wav'), 'temporary complete mix');
  await fs.writeFile(path.join(source, 'qa/temp-library-stem.wav'), 'protected stem');
  await fs.writeFile(path.join(source, 'sources/take.mp4'), 'original take');
  await fs.writeFile(path.join(source, 'refs/portrait.png'), 'original reference');
  for (const file of [...extraFiles, 'renders/cache/pass.mp4', 'qa/edge-test.mp4', 'audio/master.wav',
    'audio/mix-master-v1.wav', 'audio/mix-master-v1.premaster.wav', 'audio/mix-stem.wav',
    'audio/V1-stem.wav', 'audio/mix-v1.wav', 'audio/mix-v2-fixed.wav', 'audio/mix-v1-stem.wav',
    'edit/mix-v1.wav', 'edit/mix-master-v2-fixed.wav', 'edit/mix-stem.wav',
    'edit/mix-master-v1-stem.wav', 'renders/source.mp4', 'audio/mix-v3/complete.wav',
    'audio/mix-v3/music.wav', 'audio/mix-v3/voice.wav', 'audio/mix-v3/effects.wav',
    'audio/mix-v3/ambience.wav', 'audio/mix-v3/complete-stem.wav',
    'render/v1/frames/slide-0001.png', 'render/v1/contact.png',
    'edit/v4/00-S01.mp4', 'edit/v4/09-T01.mp4', 'edit/v4/picture.mp4', 'edit/v4-4k/counterpart.mp4',
    'edit/v4/title.mp4', 'edit/v4/source.mp4', 'edit/v4/complete.wav', 'edit/v4/score.wav', 'edit/v4/complete-stem.wav']) {
    await fs.mkdir(path.dirname(path.join(source, file)), { recursive: true });
    await fs.writeFile(path.join(source, file), `fixture ${file}`);
  }
  const sha256 = createHash('sha256').update(await fs.readFile(master)).digest('hex');
  await archiveWorkspace(repo, slug);
  const selection = { schemaVersion: 1, slug, master: { path: 'final/v2-4k/film.mp4', sha256 },
    dependencyReview: 'Original takes, score, reference and edit metadata retained. Only derived media selected.',
    remove: [{ path: 'final/v1/film.mp4', reason: 'superseded edit' }, { path: 'edit/soundtrack-v1.wav', reason: 'intermediate mix' }] };
  const receipt = 'data/release-receipts/example/retention';
  return { repo, root, selection, receipt };
}

test('retention plan is read-only; apply preserves sources, metadata and master, and purge is repeatable', async t => {
  const { repo, root, selection, receipt } = await fixture(t);
  const before = await fs.readFile(path.join(root, MANIFEST));
  const plan = await planRetention(repo, selection);
  assert.equal(plan.files, 2);
  assert.deepEqual(await fs.readFile(path.join(root, MANIFEST)), before);
  await assert.rejects(fs.stat(path.join(repo, receipt)), { code: 'ENOENT' });
  const applied = await applyRetention(repo, plan, receipt);
  assert.equal(applied.phase, 'verified-awaiting-purge');
  assert.equal((await verifyArchive(repo, selection.slug)).verified, true);
  await assert.rejects(fs.stat(path.join(root, 'final/v1/film.mp4')), { code: 'ENOENT' });
  assert.equal(await fs.readFile(path.join(root, 'sources/take.mp4'), 'utf8'), 'original take');
  assert.equal(await fs.readFile(path.join(root, 'edit/score.wav'), 'utf8'), 'original music');
  assert.equal(await fs.readFile(path.join(root, 'final/v1/delivery.json'), 'utf8'), '{"historical":true}');
  assert.equal((await purgeRetention(repo, receipt)).phase, 'complete');
  await assert.rejects(fs.stat(path.join(repo, receipt, 'quarantine')), { code: 'ENOENT' });
  assert.equal((await purgeRetention(repo, receipt)).phase, 'complete');
  assert.deepEqual(await fs.readFile(path.join(repo, receipt, 'before-manifest.json')), before);
});

test('selection refuses source media, metadata, traversal, duplicates, wrong master and a selected master', async t => {
  const { repo, selection } = await fixture(t);
  for (const file of ['sources/take.mp4', 'refs/portrait.png', 'edit/score.wav', 'final/v1/delivery.json',
    '../elsewhere.mp4', 'final/v2-4k/film.mp4']) {
    await assert.rejects(planRetention(repo, { ...selection, remove: [{ path: file, reason: 'remove' }] }));
  }
  await assert.rejects(planRetention(repo, { ...selection, remove: [...selection.remove, selection.remove[0]] }), /duplicate/);
  await assert.rejects(planRetention(repo, { ...selection, master: { ...selection.master, sha256: 'a'.repeat(64) } }), /hash mismatch/);
  await assert.rejects(planRetention(repo, { ...selection, dependencyReview: '' }), /Dependency review/);
});

test('explicit hashed custom derivatives use the same verified quarantine and purge transaction', async t => {
  const { repo, root, selection, receipt } = await fixture(t);
  const extra = [];
  for (const [file, derivativeClass] of [['renders/cache/pass.mp4', 'render-cache'],
    ['qa/edge-test.mp4', 'qa-render'], ['audio/master.wav', 'complete-mix'],
    ['audio/mix-master-v1.wav', 'complete-mix'], ['audio/mix-master-v1.premaster.wav', 'complete-mix'],
    ['edit/mix-v1.wav', 'complete-mix'], ['edit/mix-master-v2-fixed.wav', 'complete-mix'],
    ['audio/mix-v1.wav', 'complete-mix'], ['audio/mix-v2-fixed.wav', 'complete-mix']]) {
    const sha256 = createHash('sha256').update(await fs.readFile(path.join(root, file))).digest('hex');
    extra.push({ path: file, sha256, derivativeClass, reason: 'Reviewed regenerable derivative; inputs retained' });
  }
  const plan = await planRetention(repo, { ...selection, remove: [...selection.remove, ...extra] });
  assert.equal(plan.files, 11);
  await applyRetention(repo, plan, receipt);
  assert.equal((await purgeRetention(repo, receipt)).removedFiles, 11);
  for (const item of extra) await assert.rejects(fs.stat(path.join(root, item.path)), { code: 'ENOENT' });
  for (const file of ['audio/V1-stem.wav', 'audio/mix-stem.wav', 'audio/mix-v1-stem.wav', 'edit/mix-stem.wav', 'edit/mix-master-v1-stem.wav', 'renders/source.mp4', 'sources/take.mp4'])
    assert.ok((await fs.stat(path.join(root, file))).isFile());
  assert.equal((await verifyArchive(repo, selection.slug)).verified, true);
});

test('custom derivative review cannot omit hashes or authorize source, stem or metadata paths', async t => {
  const { repo, root, selection } = await fixture(t);
  const file = 'renders/cache/pass.mp4';
  const sha256 = createHash('sha256').update(await fs.readFile(path.join(root, file))).digest('hex');
  const item = { path: file, sha256, derivativeClass: 'render-cache', reason: 'Reviewed cache' };
  for (const bad of [{ ...item, sha256: undefined }, { ...item, sha256: 'a'.repeat(64) },
    { ...item, derivativeClass: undefined }, { ...item, derivativeClass: 'anything' },
    { ...item, path: 'sources/take.mp4' }, { ...item, path: 'renders/source.mp4' },
    { ...item, path: 'refs/portrait.png' }, { ...item, path: 'final/v1/delivery.json' },
    { ...item, path: 'audio/V1-stem.wav', derivativeClass: 'complete-mix' },
    { ...item, path: 'audio/mix-stem.wav', derivativeClass: 'complete-mix' },
    { ...item, path: 'audio/mix-v1-stem.wav', derivativeClass: 'complete-mix' },
    { ...item, path: 'audio/mix-v1.wav', derivativeClass: 'complete-mix', sha256: undefined },
    { ...item, path: 'audio/mix-v1.wav', derivativeClass: 'complete-mix', sha256: 'a'.repeat(64) },
    { ...item, path: 'edit/mix-stem.wav', derivativeClass: 'complete-mix' },
    { ...item, path: 'edit/mix-master-v1-stem.wav', derivativeClass: 'complete-mix' },
    { ...item, path: 'edit/mix-v1.wav', derivativeClass: 'complete-mix', sha256: undefined },
    { ...item, path: 'edit/mix-v1.wav', derivativeClass: 'complete-mix', sha256: 'a'.repeat(64) },
    { ...item, path: 'audio/mix-master-v1.wav', derivativeClass: 'complete-mix', sha256: undefined },
    { ...item, path: 'audio/mix-master-v1.wav', derivativeClass: 'complete-mix', sha256: 'a'.repeat(64) }])
    await assert.rejects(planRetention(repo, { ...selection, remove: [bad] }));
});

test('nested complete mixes require exact review and leave adjacent stems intact', async t => {
  const { repo, root, selection, receipt } = await fixture(t);
  const file = 'audio/mix-v3/complete.wav';
  const sha256 = createHash('sha256').update(await fs.readFile(path.join(root, file))).digest('hex');
  const item = { path: file, sha256, derivativeClass: 'complete-mix', reason: 'Reviewed complete mix; source stems and recipe retained' };
  for (const bad of [{ ...item, sha256: undefined }, { ...item, sha256: 'a'.repeat(64) },
    { ...item, derivativeClass: undefined }, { ...item, path: 'audio/mix-v3/complete-stem.wav' }])
    await assert.rejects(planRetention(repo, { ...selection, remove: [bad] }));
  const protectedFiles = ['music.wav', 'voice.wav', 'effects.wav', 'ambience.wav', 'complete-stem.wav'];
  const before = new Map();
  for (const name of protectedFiles) {
    const stem = `audio/mix-v3/${name}`, bytes = await fs.readFile(path.join(root, stem));
    before.set(stem, bytes);
    await assert.rejects(planRetention(repo, { ...selection, remove: [{ ...item, path: stem,
      sha256: createHash('sha256').update(bytes).digest('hex') }] }), /protected removal path/);
  }
  const plan = await planRetention(repo, { ...selection, remove: [item] });
  await applyRetention(repo, plan, receipt);
  assert.equal((await purgeRetention(repo, receipt)).removedFiles, 1);
  await assert.rejects(fs.stat(path.join(root, file)), { code: 'ENOENT' });
  for (const [stem, bytes] of before) assert.deepEqual(await fs.readFile(path.join(root, stem)), bytes);
  assert.equal((await verifyArchive(repo, selection.slug)).verified, true);
});

test('versioned mixdowns require reviewed hashes and preserve neighboring stems and QA', async t => {
  const mixes = ['audio/stems/v5-4k/complete-mix.wav', 'audio/stems/v4-native/complete-mix.wav',
    'audio/stems/balance-r2-02/complete-mix.wav', 'audio/stems/court-01/complete-mix.wav',
    'qa/court-01/mix-pass/complete-mix.wav', 'qa/court-01/timing-test/audio/stems/court-01/complete-mix.wav',
    'audio/tests/nativer2-01.wav', 'audio/tests/native03.m4a', 'qa/revision-04/assets/mix.m4a',
    'qa/revision-04/assets/mix-ms.m4a', 'qa/revision-04/assets/roundtrip.m4a'];
  const keep = ['audio/stems/v5-4k/insert.wav', 'audio/stems/v5-4k/footsteps.wav',
    'audio/stems/v4-native/hall.wav', 'audio/stems/court-01/complete-mix-stem.wav',
    'audio/stems/original-01/complete-mix.wav', 'audio/stems/source-r2-01/complete-mix.wav',
    'audio/stems/complete-mix.wav', 'audio/source/v4-native/complete-mix.wav',
    'qa/court-01/mix-pass/air.wav', 'qa/court-01/timing-test/audio/stems/court-02/complete-mix.wav',
    'qa/revision-04/assets/voice.m4a', 'audio/tests/native03-stem.wav', 'audio/tests/native03.json'];
  const { repo, root, selection, receipt } = await fixture(t, [...mixes, ...keep]);
  const reviewed = async file => ({ path: file, derivativeClass: 'complete-mix', reason: 'Verified full mixdown',
    sha256: createHash('sha256').update(await fs.readFile(path.join(root, file))).digest('hex') });
  const remove = await Promise.all(mixes.map(reviewed));
  for (const bad of [{ ...remove[0], sha256: undefined }, { ...remove[0], sha256: '0'.repeat(64) },
    { ...remove[0], derivativeClass: undefined }, { ...remove[0], derivativeClass: 'qa-render' }])
    await assert.rejects(planRetention(repo, { ...selection, remove: [bad] }));
  for (const file of keep)
    await assert.rejects(planRetention(repo, { ...selection, remove: [await reviewed(file)] }), /protected removal path/);
  const plan = await planRetention(repo, { ...selection, remove });
  await applyRetention(repo, plan, receipt);
  assert.equal((await purgeRetention(repo, receipt)).removedFiles, mixes.length);
  for (const file of keep)
    assert.equal(await fs.readFile(path.join(root, file), 'utf8'), 'fixture ' + file);
  assert.equal((await verifyArchive(repo, selection.slug)).verified, true);
});

test('stale or changed plans, unsafe receipt paths and archive locks fail before removal', async t => {
  const { repo, root, selection, receipt } = await fixture(t);
  const plan = await planRetention(repo, selection);
  await assert.rejects(applyRetention(repo, { ...plan, bytes: plan.bytes + 1 }, receipt), /stale or altered/);
  await assert.rejects(applyRetention(repo, plan, 'data/workspace-archive/receipt'), /outside archives/);
  await fs.writeFile(path.join(repo, 'data/.workspace-archive.lock'), 'held');
  await assert.rejects(applyRetention(repo, plan, receipt), /holds the lock/);
  await fs.unlink(path.join(repo, 'data/.workspace-archive.lock'));
  await fs.writeFile(path.join(root, 'final/v1/film.mp4'), 'changed render');
  await assert.rejects(applyRetention(repo, plan, receipt), /mismatch/);
  assert.equal(await fs.readFile(path.join(root, 'final/v1/film.mp4'), 'utf8'), 'changed render');
});

test('a mid-move failure rolls back moved files and preserves the original seal', async t => {
  const { repo, root, selection, receipt } = await fixture(t);
  const plan = await planRetention(repo, selection), original = fs.rename;
  fs.rename = async (from, to) => {
    if (from === path.join(root, 'final/v1/film.mp4')) throw new Error('simulated move failure');
    return original(from, to);
  };
  try { await assert.rejects(applyRetention(repo, plan, receipt), /simulated move failure/); }
  finally { fs.rename = original; }
  assert.equal((await verifyArchive(repo, selection.slug)).inventorySha256, plan.beforeInventorySha256);
  assert.equal(JSON.parse(await fs.readFile(path.join(repo, receipt, 'transaction.json'))).phase, 'rolled-back');
  await assert.rejects(purgeRetention(repo, receipt), /not verified/);
});

test('purge refuses a changed quarantine file or archive; interrupted deletion resumes', async t => {
  const { repo, root, selection, receipt } = await fixture(t);
  const plan = await planRetention(repo, selection);
  await applyRetention(repo, plan, receipt);
  const q = path.join(repo, receipt, 'quarantine/edit/soundtrack-v1.wav');
  const bytes = await fs.readFile(q);
  await fs.writeFile(q, 'changed');
  await assert.rejects(purgeRetention(repo, receipt), /File changed/);
  await fs.writeFile(q, bytes);
  await fs.writeFile(path.join(root, 'unexpected'), 'writer');
  await assert.rejects(purgeRetention(repo, receipt), /mismatch/);
  await fs.unlink(path.join(root, 'unexpected'));
  const original = fs.unlink;
  fs.unlink = async file => {
    if (file === path.join(repo, receipt, 'quarantine/final/v1/film.mp4')) throw new Error('simulated unlink failure');
    return original(file);
  };
  try { await assert.rejects(purgeRetention(repo, receipt), /simulated unlink failure/); }
  finally { fs.unlink = original; }
  assert.equal((await purgeRetention(repo, receipt)).phase, 'complete');
});

test('symlink substitutions and an existing receipt are refused', async t => {
  const { repo, root, selection, receipt } = await fixture(t);
  const plan = await planRetention(repo, selection);
  await fs.mkdir(path.join(repo, receipt), { recursive: true });
  await assert.rejects(applyRetention(repo, plan, receipt), /already exists/);
  await fs.rmdir(path.join(repo, receipt));
  await fs.unlink(path.join(root, 'final/v1/film.mp4'));
  await fs.symlink(path.join(root, 'sources/take.mp4'), path.join(root, 'final/v1/film.mp4'));
  await assert.rejects(applyRetention(repo, plan, receipt), /link or special/);
});

test('frame caches are removable only as hashed PNG frames inside a version frames folder', async t => {
  const { repo, root, selection, receipt } = await fixture(t);
  const file = 'render/v1/frames/slide-0001.png';
  const sha256 = createHash('sha256').update(await fs.readFile(path.join(root, file))).digest('hex');
  const item = { path: file, sha256, derivativeClass: 'frame-cache', reason: 'Rasterized frame; authored source retained' };
  for (const bad of [{ ...item, sha256: undefined }, { ...item, derivativeClass: undefined },
    { ...item, path: 'render/v1/contact.png' }, { ...item, path: 'refs/portrait.png' }])
    await assert.rejects(planRetention(repo, { ...selection, remove: [bad] }));
  const plan = await planRetention(repo, { ...selection, remove: [item] });
  await applyRetention(repo, plan, receipt);
  assert.equal((await purgeRetention(repo, receipt)).removedFiles, 1);
  await assert.rejects(fs.stat(path.join(root, file)), { code: 'ENOENT' });
  assert.ok((await fs.stat(path.join(root, 'render/v1/contact.png'))).isFile());
  assert.equal((await verifyArchive(repo, selection.slug)).verified, true);
});

test('versioned edit caches require hashes and preserve reusable titles and stems', async t => {
  const { repo, root, selection, receipt } = await fixture(t);
  const paths = ['edit/v4/00-S01.mp4', 'edit/v4/09-T01.mp4', 'edit/v4/picture.mp4', 'edit/v4-4k/counterpart.mp4', 'edit/v4/complete.wav'];
  const digest = async file => createHash('sha256').update(await fs.readFile(path.join(root, file))).digest('hex');
  const remove = await Promise.all(paths.map(async file => ({ path: file, sha256: await digest(file), derivativeClass: file.endsWith('.wav') ? 'complete-mix' : 'render-cache', reason: 'Reviewed custom edit derivative' })));
  for (const item of remove) for (const bad of [{ ...item, sha256: undefined }, { ...item, sha256: 'a'.repeat(64) }, { ...item, derivativeClass: undefined }])
    await assert.rejects(planRetention(repo, { ...selection, remove: [bad] }), /reviewed|removal path|mismatch/i);
  const protectedPaths = ['edit/v4/title.mp4', 'edit/v4/source.mp4', 'edit/v4/score.wav', 'edit/v4/complete-stem.wav'];
  for (const file of protectedPaths)
    await assert.rejects(planRetention(repo, { ...selection, remove: [{ path: file, derivativeClass: file.endsWith('.wav') ? 'complete-mix' : 'render-cache', sha256: await digest(file), reason: 'Must stay protected' }] }), /protected removal path/);
  const plan = await planRetention(repo, { ...selection, remove });
  await applyRetention(repo, plan, receipt);
  assert.equal((await purgeRetention(repo, receipt)).removedFiles, paths.length);
  for (const file of protectedPaths) assert.ok((await fs.stat(path.join(root, file))).isFile());
  assert.equal((await verifyArchive(repo, selection.slug)).verified, true);
});

test('temporary QA mix requires its exact name, review class and matching hash', async t => {
  const { repo, root, selection, receipt } = await fixture(t);
  const file = 'qa/temp-library-mix.wav', stem = 'qa/temp-library-stem.wav';
  const digest = async name => createHash('sha256').update(await fs.readFile(path.join(root, name))).digest('hex');
  const item = { path: file, sha256: await digest(file), derivativeClass: 'complete-mix', reason: 'Reviewed temporary full mix' };
  for (const bad of [{ ...item, sha256: undefined }, { ...item, sha256: 'a'.repeat(64) },
    { ...item, derivativeClass: undefined }, { ...item, path: stem, sha256: await digest(stem) }])
    await assert.rejects(planRetention(repo, { ...selection, remove: [bad] }));
  const plan = await planRetention(repo, { ...selection, remove: [item] });
  await applyRetention(repo, plan, receipt);
  assert.equal((await purgeRetention(repo, receipt)).removedFiles, 1);
  await assert.rejects(fs.stat(path.join(root, file)), { code: 'ENOENT' });
  assert.equal(await fs.readFile(path.join(root, stem), 'utf8'), 'protected stem');
});

test('Just One More legacy mixes require the matching project, class and digest and preserve adjacent stems', async t => {
  const mixes = ['draft1/assembly0/mix.wav', 'edit/mix.wav', 'edit/mix-r1.wav', 'edit/motion.wav',
    'motion/mix/mix.wav', 'revise3/mix/mix.wav', 'finish4/mix/mix.wav'];
  const stem = 'draft1/assembly0/steps.wav';
  const { repo, root, selection, receipt } = await fixture(t, [...mixes, stem], 'dom-the-clown-part-3-v1');
  const item = file => ({ path: file, derivativeClass: 'complete-mix', reason: 'verified full mix',
    sha256: createHash('sha256').update('fixture ' + file).digest('hex') });
  const remove = mixes.map(item);
  const other = await fixture(t, mixes);
  for (const entry of remove) {
    await assert.rejects(planRetention(other.repo, { ...other.selection, remove: [entry] }), /Unsafe/);
  }
  await assert.rejects(planRetention(repo, { ...selection, remove: [item(stem)] }), /Unsafe/);
  await assert.rejects(planRetention(repo, { ...selection, remove: [{ ...remove[0], derivativeClass: undefined }] }), /Unsafe/);
  await assert.rejects(planRetention(repo, { ...selection, remove: [{ ...remove[0], sha256: '0'.repeat(64) }] }), /SHA-256/);
  const plan = await planRetention(repo, { ...selection, remove });
  assert.equal(plan.files, mixes.length);
  await applyRetention(repo, plan, receipt);
  assert.equal((await purgeRetention(repo, receipt)).phase, 'complete');
  assert.equal(await fs.readFile(path.join(root, stem), 'utf8'), 'fixture ' + stem);
});
