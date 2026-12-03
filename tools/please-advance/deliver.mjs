/** Use maintained delivery functions with project analysis and deferred global search. */
import path from 'node:path';
import { registerEditClips, assemble, review } from '../production/edit.mjs';
import { processProject } from '../production/clip-analysis-workflow.mjs';

const [workspace, version, ...extra] = process.argv.slice(2);
if (!workspace || !version || extra.length) throw new Error('Usage: deliver.mjs WORKSPACE VERSION');
const root = path.resolve(workspace), catalogRoot = process.cwd();
const { projectId } = registerEditClips(root, version, { catalogRoot });
const analysis = await processProject(projectId, catalogRoot, { deferSearchRefresh: true });
if (analysis.status !== 'complete') throw new Error('Required project analysis is incomplete');
const delivery = assemble(root, version, { catalogRoot });
registerEditClips(root, version, { catalogRoot, delivered: true });
const player = review(root, version, { catalogRoot });
console.log(JSON.stringify({ ...delivery, ...player,
  analysis: { status: analysis.status, clips: analysis.clips,
    report: analysis.report, humanReview: analysis.humanReview,
    index: analysis.index } }, null, 2));
