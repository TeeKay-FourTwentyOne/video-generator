import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const provisioned = 'data/tools/clip-analysis/semantic-v1/python/bin/python';
const python = fs.existsSync(provisioned) ? provisioned : 'python3';
const pillow = spawnSync(python, ['-c', 'import PIL']).status === 0;

function fixture(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'session-qa-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  // Exercise preparation and recording offline, including with a stale model setting.
  fs.writeFileSync(path.join(dir, 'sitecustomize.py'), `
import sys
def check(event, args):
    if event == 'socket.connect' or (event == 'open' and str(args[0]).endswith(('config.json', 'cost-ledger.jsonl'))):
        raise RuntimeError('Unexpected provider access')
sys.addaudithook(check)
`);
  function run(tool, args, status) {
    const result = spawnSync(python, [`tools/${tool}.py`, ...args], {
      encoding: 'utf8', env: { ...process.env, PYTHONPATH: dir, VIDEO_CLAUDE_MODEL: 'sonnet' }
    });
    assert.equal(result.status, status, result.stderr || result.stdout);
    return result.stdout;
  }
  function prepare(tool, ...args) {
    const data = JSON.parse(run(tool, [...args, '--qa-dir', dir], 4));
    assert.equal(data.status, 'needs-review');
    assert.equal(data.verdict, undefined);
    assert.deepEqual(JSON.parse(fs.readFileSync(data.packet)), data);
    for (const image of data.images) assert.ok(fs.statSync(image.path).size > 0);
    return data;
  }
  function record(packet, findings, status) {
    const file = path.join(dir, 'findings.json');
    fs.writeFileSync(file, JSON.stringify(findings));
    const output = run('session_qa', [packet.packet, file], status);
    if (status !== 2) return JSON.parse(output);
  }
  return { dir, run, prepare, record };
}

test('frame and anchor review need inspection, reject model switches and verify references', t => {
  const { dir, prepare, run, record } = fixture(t);
  const frame = path.join(dir, 'frame.png');
  const ref = path.join(dir, 'reference.png');
  execFileSync('ffmpeg', ['-v', 'error', '-f', 'lavfi', '-i', 'color=blue:s=64x64', '-frames:v', '1', frame]);
  fs.copyFileSync(frame, ref);
  const args = [frame, '--ref', ref + ':plate', '--preserve', 'blue', '--change', 'none'];
  run('frame-qa', [...args, '--model=sonnet'], 2);
  run('anchor-drift', [ref, frame, '--model-id=claude-sonnet-5-5'], 2);
  const a = prepare('frame-qa', ...args);
  assert.deepEqual(a.images.map(i => i.role), ['generated', 'plate']);
  assert.match(a.prompt, /blue/);
  const b = prepare('anchor-drift', ref, frame, '--mode=return-shot', '--elapsed-action=Light fades');
  assert.match(b.prompt, /Light fades/);
  const findings = { summary: 'Same blue plate.', violations: [], verdict: 'pass' };
  record(b, {}, 2);
  assert.equal(record(b, findings, 0).status, 'reviewed');
  record(b, findings, 2); // immutable
  fs.appendFileSync(ref, 'changed');
  record(a, { summary: 'Same color.', issues: [], verdict: 'accept' }, 2);
  assert.ok(!fs.existsSync(path.join(path.dirname(a.packet), 'review.json')));
});

test('video QA retains context, dense grids and timestamped flags without provider access',
  { skip: !pillow && 'requires the local Pillow environment' }, t => {
    const { dir, run, prepare, record } = fixture(t);
    const video = path.join(dir, 'movement.mp4');
    execFileSync('ffmpeg', ['-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=160x90:r=25:d=1', video]);
    for (const tool of ['clip-qa', 'clone-check']) run(tool, [video, '--model=sonnet'], 2);
    const overview = prepare('clip-qa', video, '--context=No extra figure');
    assert.match(overview.prompt, /No extra figure/);
    assert.equal(overview.timestamps.length, 8);
    const dense = prepare('clone-check', video, '--expected=1', '--whole', '--step=0.05');
    assert.equal(dense.images.length, 2);
    assert.equal(dense.capped, false);
    assert.equal(dense.source.sha256, overview.source.sha256);
    const findings = { subject: 'test figure', expected_count: 1, max_count_observed: 2,
      doublings: [{ timestamp_range: [.2, .4], severity: 'high', description: 'Synthetic duplicate' }],
      clean_ranges: [], recommendation: 'regenerate' };
    assert.equal(record(dense, findings, 3).status, 'flagged');
    fs.appendFileSync(overview.images[0].path, 'changed');
    record(overview, { subject_action: 'Moving bars', anomalies: [], clean_ranges: [], recommendation: 'use_as_is' }, 2);
  });

test('batch gate keeps unreviewed evidence pending across runs',
  { skip: !pillow && 'requires the local Pillow environment' }, t => {
    const { dir, run } = fixture(t);
    const video = path.join(dir, 'S01_RAW.mp4');
    const manifest = path.join(dir, 'manifest.json');
    execFileSync('ffmpeg', ['-v', 'error', '-f', 'lavfi', '-i', 'color=blue:s=160x90:r=25:d=1', video]);
    fs.writeFileSync(manifest, JSON.stringify({ slug: 'fixture',
      shots: [{ id: 'S01', status: 'generated', clip: path.basename(video), seconds: 1, motion: true }] }));
    run('vertical/gate-runner', ['--manifest', manifest], 4);
    const [shot] = JSON.parse(fs.readFileSync(manifest)).shots;
    assert.equal(shot.status, 'needs-review');
    for (const tool of ['clip_qa', 'clone_check']) {
      assert.equal(shot.verdicts[tool].exit, 4);
      assert.ok(fs.existsSync(shot.verdicts[tool].packet));
    }
    run('vertical/gate-runner', ['--manifest', manifest], 4);
  });
