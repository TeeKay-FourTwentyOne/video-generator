import { z } from "zod";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import path from "node:path";
import { PROJECT_ROOT } from "../utils/paths.js";

const run = promisify(execFile);
/** MCP and shell use the same implementation; no second orchestration engine. */
async function invoke(args: string[]) {
  const { stdout } = await run(process.execPath, [path.join(PROJECT_ROOT, "tools/production/film.mjs"), ...args],
    { cwd: PROJECT_ROOT, maxBuffer: 4 * 1024 * 1024 });
  return { content: [{ type: "text" as const, text: stdout }] };
}
const workspace = z.string().describe("Project-local workspace under data/workspace");
export const productionTools = {
  production_clips: {
    name: "production_clips", description: "Search the shared clip catalog, inspect public metadata and recorded uses, or resolve a verified local master by stable clip ID. Read-only; no provider calls.",
    inputSchema: { command: z.enum(["search", "show", "resolve", "analytics"]), query: z.string().optional() },
    handler: async (a: { command: string; query?: string }) => invoke(["clips", a.command, ...(a.query ? [a.query] : [])]),
  },
  production_doctor: {
    name: "production_doctor", description: "Inspect local prerequisites and credential presence. No network calls or installations.",
    inputSchema: {}, handler: async () => invoke(["doctor"]),
  },
  production_init: {
    name: "production_init", description: "Create a local workspace with a stable project identity and all-in ledger from the user's explicit spend authorization. Never resets an existing budget.",
    inputSchema: { workspace, limitUsd: z.number().positive(), authorization: z.string().min(1),
      projectId: z.string().max(100).regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/).optional()
        .describe("Stable public project ID shared by versioned workspaces and briefs; omit only for legacy initialization") },
    handler: async (a: { workspace: string; limitUsd: number; authorization: string; projectId?: string }) =>
      invoke(["init", a.workspace, String(a.limitUsd), a.authorization, ...(a.projectId === undefined ? [] : [`--project-id=${a.projectId}`])]),
  },
  production_status: {
    name: "production_status", description: "Read the all-in budget and reservation states. Local only.",
    inputSchema: { workspace }, handler: async (a: { workspace: string }) => invoke(["status", a.workspace]),
  },
  production_plan: {
    name: "production_plan", description: "Validate the film plan and quote Veo, MiniMax, Runway or Google Omni shots, including reference charges or bounded token reservations. No provider calls or spend.",
    inputSchema: { workspace }, handler: async (a: { workspace: string }) => invoke(["plan", a.workspace]),
  },
  production_submit: {
    name: "production_submit", description: "Submit one authorized planned shot after an atomic budget reservation. Stable request IDs prevent duplicate paid submissions.",
    inputSchema: { workspace, shotId: z.string() },
    handler: async (a: { workspace: string; shotId: string }) => invoke(["submit", a.workspace, a.shotId]),
  },
  production_poll: {
    name: "production_poll", description: "Poll once and retrieve an existing shot operation. Saves source hash, metadata and a private analysis request. Never generates or resubmits.",
    inputSchema: { workspace, shotId: z.string() },
    handler: async (a: { workspace: string; shotId: string }) => invoke(["poll", a.workspace, a.shotId]),
  },
  production_image: {
    name: "production_image", description: "Generate one planned anchor through the existing Google provider, with a prior ledger reservation. No automatic retries.",
    inputSchema: { workspace, requestFile: z.string().describe("Workspace-relative JSON request, with promptFile, refs, id, aspectRatio and output") },
    handler: async (a: { workspace: string; requestFile: string }) => invoke(["image", a.workspace, a.requestFile]),
  },
  production_assemble: {
    name: "production_assemble", description: "Complete local project clip analysis using the configured profile, then render a new edit from source hashes and accepted frame ranges. Refuses incomplete required analysis and existing output versions.",
    inputSchema: { workspace, version: z.string() },
    handler: async (a: { workspace: string; version: string }) => invoke(["assemble", a.workspace, a.version]),
  },
  production_review: {
    name: "production_review", description: "Complete and verify local project clip analysis, then build a native-resolution review player with shot navigation and delivery evidence. Model observations remain separate from human review.",
    inputSchema: { workspace, version: z.string() },
    handler: async (a: { workspace: string; version: string }) => invoke(["review", a.workspace, a.version]),
  },
  production_finish: {
    name: "production_finish", description: "Finish a verified delivery into a higher-resolution master: register and analyze the prepared counterparts, cut the same integer frame ranges from them, copy the base soundtrack unchanged, verify frames and audio identity, and record uses. No upscaling, no provider calls.",
    inputSchema: { workspace, baseVersion: z.string(), version: z.string(),
      sourcesFile: z.string().describe("Workspace-relative JSON map {schemaVersion:1, counterparts:{<base clip ID>: <counterpart path or clip ID>}}") },
    handler: async (a: { workspace: string; baseVersion: string; version: string; sourcesFile: string }) =>
      invoke(["finish", a.workspace, a.baseVersion, a.version, `--sources=${a.sourcesFile}`]),
  },
};
