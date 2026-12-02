/** Project-scoped analysis plus maintained assembly; defer unrelated search refresh. */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { importClip, recordUse } from '../production/clip-library.mjs';
import { registerEditClips, assemble, review } from '../production/edit.mjs';
import { processProject, checkProject } from '../production/clip-analysis-workflow.mjs';
const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const workspace = path.resolve(process.argv[2]);
const version = process.argv[3];
if (!workspace.startsWith(path.join(repo, 'data/workspace/') ) || !/^[a-z0-9_-]+$/.test(version)) throw new Error('Expected a local workspace and new edit version');
const identity = JSON.parse(fs.readFileSync(path.join(workspace,'workspace.json')));
if (identity.projectId !== 'under-glass') throw new Error('This recipe is only for UNDER GLASS');
const bridge = importClip(path.join(workspace, 'edit/bridge-01.mp4'), {
  kind: 'derived', collections: ['under-glass'], labels: ['UNDER GLASS first join: two local intermediate frames'],
  tags: ['optical-flow', 'continuity-bridge']
});
fs.writeFileSync(path.join(workspace, 'edit/bridge-import.json'), JSON.stringify(bridge, null, 2)+'\n');
const recipe = JSON.parse(fs.readFileSync(path.join(workspace,'edit/bridge-01.json'))).bridges[0];
for (const [i, endpoint] of [recipe.from, recipe.to].entries()) recordUse({clipId:endpoint.clipId,projectId:'under-glass',editVersion:'derived/bridge-01',segmentIndex:i,shotId:i===0?'S01':'S02',status:'rendered',evidence:'hash-bound-optical-flow-endpoint',range:{unit:'frames',start:endpoint.frame,length:1,fps:24},timelineStartFrame:null,outputSha256:bridge.sha256});
registerEditClips(workspace, version);
let analysis = await processProject('under-glass', repo, {deferSearchRefresh:true,progress:e=>process.stderr.write(JSON.stringify(e)+'\n')});
if (analysis.status !== 'complete') analysis = await checkProject('under-glass', repo);
if (analysis.status !== 'complete') throw new Error('Project extraction remains incomplete; preserve diagnostics');
const delivery = assemble(workspace, version);
const player = review(workspace, version, {overlay:false});
console.log(JSON.stringify({delivery,player,analysis:{clips:analysis.clips,status:analysis.status,searchRefresh:'deferred',humanReview:analysis.humanReview}},null,2));
