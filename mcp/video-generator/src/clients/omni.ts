/** Google Cloud Interactions. One reserved POST, durable identity, bounded GETs. */
import fs from "node:fs";
import path from "node:path";
import { createHash, randomUUID } from "node:crypto";
import { spawnSync } from "node:child_process";
import { getGoogleAccessToken } from "./google-auth.js";
import { resolvePath } from "../utils/paths.js";
import { atomicJson, readLedger, reserveSpend, updateSpend, reconcileSpend } from "../production/ledger.js";
import { OMNI_MODEL, OMNI_MAX_BODY_BYTES, OMNI_MAX_VIDEO_BYTES, omniInteractionId, omniRequestId, prepareOmniMedia, omniUsageCost,
  type OmniSpec, type OmniParent } from "../production/omni-spec.js";
import { readGenerationSnapshot, saveGenerationSnapshot, snapshotHash } from "../../../../tools/production/generation-snapshot.mjs";

export interface OmniSubmitOptions extends OmniSpec { budgetFile: string; requestId: string }
interface Auth { accessToken: string; projectId: string }
export interface OmniPollResult {
  done: boolean; operationName: string; model: string; status: string; createdAt?: string; error?: string;
  usage?: Record<string, any>;
  video?: { data: string; sha256: string; bytes: number; mimeType: "video/mp4" };
}
function paths(budgetFile: string, requestId: string) {
  if (typeof budgetFile !== "string" || !budgetFile) throw new Error("Omni requires an authorized production budgetFile");
  omniRequestId(requestId);
  const budget = resolvePath(budgetFile), root = path.dirname(budget), operations = path.join(root, "operations");
  const files = { budget, journal: path.join(operations, `${requestId}.json`),
    snapshot: path.join(operations, `${requestId}.request.json`), poll: path.join(operations, `${requestId}.poll.json`),
    asset: path.join(operations, `${requestId}.asset.json`) };
  for (const target of Object.values(files)) for (let p = target; p !== path.dirname(p); p = path.dirname(p)) {
    try { if (fs.lstatSync(p).isSymbolicLink()) throw new Error("Omni operation paths cannot contain symlinks"); }
    catch (e: any) { if (e.code !== "ENOENT") throw e; }
  }
  return files;
}
function readJson(filename: string): any {
  try { return JSON.parse(fs.readFileSync(filename, "utf8")); }
  catch { throw new Error("Omni private record is missing or unreadable; restore original evidence"); }
}
function savedAttempt(budgetFile: string, requestId: string) {
  const files = paths(budgetFile, requestId);
  const entry = readLedger(files.budget).entries.find(e => e.id === requestId);
  if (!entry || entry.category !== "google-omni" || (entry.model && entry.model !== OMNI_MODEL)) throw new Error("No matching Omni reservation");
  const journal = readJson(files.journal);
  if (journal.provider !== "google-omni" || journal.requestId !== requestId || journal.fingerprint !== entry.fingerprint
    || (journal.operationName && entry.operationName && journal.operationName !== entry.operationName))
    throw new Error("Omni journal differs from its reservation");
  const snapshot = readGenerationSnapshot(files.budget, requestId, { provider: "google-omni", model: OMNI_MODEL,
    fingerprint: entry.fingerprint, snapshotSha256: journal.snapshotSha256 });
  if (!snapshot || !journal.snapshotSha256) throw new Error("Omni requires its original creation snapshot");
  return { files, entry, journal, snapshot };
}
function parentFor(options: OmniSubmitOptions): OmniParent | undefined {
  if (!options.previousRequestId) return;
  if (options.previousRequestId === options.requestId) throw new Error("An Omni edit needs a new request ID");
  const p = savedAttempt(options.budgetFile, options.previousRequestId);
  const asset = readJson(p.files.asset);
  if (!["complete", "reconciled"].includes(p.entry.status) || !p.entry.operationName
    || p.journal.operationName !== p.entry.operationName || asset.snapshotSha256 !== snapshotHash(p.snapshot)
    || !/^[a-f0-9]{64}$/.test(asset.sha256) || asset.clipId !== `clip_${asset.sha256}`
    || !Number.isSafeInteger(asset.bytes) || asset.bytes <= 0)
    throw new Error("Omni parent must have a completed, hash-bound local clip receipt");
  const q = p.snapshot.parameters;
  if (q.durationSeconds !== (options.durationSeconds ?? 8) || q.aspectRatio !== (options.aspectRatio ?? "9:16"))
    throw new Error("Omni conversational edits must retain their parent's duration and aspect ratio");
  const video = asset.probe?.streams?.find((s: any) => s.codec_type === "video");
  return { requestId: options.previousRequestId, interactionId: omniInteractionId(p.entry.operationName),
    projectId: projectId(p.journal.projectId), snapshotSha256: snapshotHash(p.snapshot), createdAt: p.snapshot.createdAt,
    source: { role: "parent_video", sha256: asset.sha256, bytes: asset.bytes, mimeType: "video/mp4",
      width: video?.width, height: video?.height, durationSeconds: q.durationSeconds } };
}
export function prepareOmniRequest(options: OmniSubmitOptions) {
  return prepareOmniMedia(options, parentFor(options));
}
function projectId(value: unknown): string {
  if (typeof value !== "string" || !/^(?:[a-z][a-z0-9-]{4,61}[a-z0-9]|[0-9]{1,24})$/.test(value)) throw new Error("Invalid Google Cloud project configuration");
  return value;
}
class OmniHttpError extends Error {
  constructor(readonly status: number) { super(`Omni HTTP ${status}; no automatic retry. Inspect private provider records.`); }
  get rejected() { return [400, 401, 403, 404, 409, 413, 422, 429].includes(this.status); }
}
function normalizedUsage(raw: any): Record<string, any> | undefined {
  if (!raw || typeof raw !== "object") return;
  const out: Record<string, any> = {};
  for (const key of ["total_input_tokens", "total_output_tokens", "total_thought_tokens", "total_tokens", "total_cached_tokens", "total_tool_use_tokens"])
    if (Object.hasOwn(raw, key)) out[key] = Number.isSafeInteger(raw[key]) && raw[key] >= 0 ? raw[key] : null;
  for (const key of ["input_tokens_by_modality", "output_tokens_by_modality"]) if (Array.isArray(raw[key]) && raw[key].length <= 16)
    out[key] = raw[key].map((r: any) => ({ modality: ["text", "image", "video", "audio", "document"].includes(r?.modality) ? r.modality : "unknown",
      tokens: Number.isSafeInteger(r?.tokens) && r.tokens >= 0 ? r.tokens : null }));
  return out;
}
function videoBytes(data: unknown): Buffer {
  if (typeof data !== "string" || data.length === 0 || data.length > Math.ceil(OMNI_MAX_VIDEO_BYTES / 3) * 4
    || data.length % 4 || !/^[A-Za-z0-9+/]+={0,2}$/.test(data)) throw new Error("Omni video is empty, malformed or exceeds 64 MiB");
  const bytes = Buffer.from(data, "base64");
  if (!bytes.length || bytes.length > OMNI_MAX_VIDEO_BYTES || bytes.toString("base64") !== data) throw new Error("Omni video has invalid base64 encoding");
  return bytes;
}
export function interpretOmniInteraction(data: any, operationName: string): OmniPollResult {
  omniInteractionId(operationName);
  const states = ["in_progress", "completed", "failed", "cancelled", "incomplete", "requires_action", "requires_continuation"];
  if (!data || data.id !== operationName || !states.includes(data.status)
    || (data.model !== undefined && data.model !== OMNI_MODEL) || (data.status === "completed" && data.model !== OMNI_MODEL))
    throw new Error("Malformed or mismatched Omni interaction");
  const result: OmniPollResult = { done: data.status !== "in_progress", operationName, model: OMNI_MODEL, status: data.status };
  if (typeof data.created === "string" && Number.isFinite(Date.parse(data.created))) result.createdAt = new Date(data.created).toISOString();
  result.usage = normalizedUsage(data.usage);
  if (!result.done) return result;
  if (data.status !== "completed") {
    result.error = `Omni interaction ${data.status}; reservation retained, no automatic continuation or retry`;
    return result;
  }
  const videos = Array.isArray(data.steps) ? data.steps.filter((s: any) => s?.type === "model_output")
    .flatMap((s: any) => Array.isArray(s.content) ? s.content : []).filter((c: any) => c?.type === "video") : [];
  if (videos.length !== 1 || videos[0].mime_type !== "video/mp4" || videos[0].uri) {
    result.error = "Omni completed without exactly one inline MP4; preserve the interaction for inspection";
    return result;
  }
  try {
    const bytes = videoBytes(videos[0].data);
    result.video = { data: videos[0].data, sha256: createHash("sha256").update(bytes).digest("hex"), bytes: bytes.length, mimeType: "video/mp4" };
  } catch { result.error = "Omni completed with invalid or oversized video data"; }
  return result;
}
export function omniPollReceipt(result: OmniPollResult) {
  return { ...result, video: result.video ? { sha256: result.video.sha256, bytes: result.video.bytes, mimeType: result.video.mimeType, inline: true } : undefined };
}

/** Dependencies are injectable for offline tests; the production client has a fixed Google endpoint. */
export function createOmniClient({ authenticate = getGoogleAccessToken,
  fetch: fetcher = (url, init) => globalThis.fetch(url, init) }: {
  authenticate?: () => Promise<Auth>; fetch?: typeof globalThis.fetch;
} = {}) {
  async function auth(expectedProject?: string) {
    let credentials: Auth;
    try { credentials = await authenticate(); }
    catch { throw new Error("Omni Google authentication failed; check private configuration"); }
    projectId(credentials.projectId);
    if (!credentials.accessToken || /[\r\n]/.test(credentials.accessToken)) throw new Error("Invalid Google authentication response");
    if (expectedProject && credentials.projectId !== expectedProject) throw new Error("Omni operation belongs to a different Google project");
    return credentials;
  }
  async function request(credentials: Auth, method: "GET" | "POST", id?: string, body?: string) {
    const url = `https://aiplatform.googleapis.com/v1beta1/projects/${projectId(credentials.projectId)}/locations/global/interactions${id ? "/" + omniInteractionId(id) : ""}`;
    let response: Response;
    try {
      response = await fetcher(url, { method, redirect: "error", signal: AbortSignal.timeout(120_000),
        headers: { Authorization: `Bearer ${credentials.accessToken}`, "Content-Type": "application/json" }, body });
    } catch { throw new Error("Omni transport failed or timed out; recover the existing interaction, never resubmit blindly"); }
    if (!response.ok) { await response.body?.cancel().catch(() => {}); throw new OmniHttpError(response.status); }
    // GET may echo the current multimodal input as well as the inline output.
    const limit = OMNI_MAX_BODY_BYTES + Math.ceil(OMNI_MAX_VIDEO_BYTES / 3) * 4 + 8 * 1024 * 1024;
    if (!response.body || Number(response.headers.get("content-length")) > limit) {
      await response.body?.cancel(); throw new Error("Omni response is missing or exceeds its bounded payload limit");
    }
    const reader = response.body.getReader(), chunks: Uint8Array[] = [];
    let size = 0;
    try {
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        size += value.byteLength;
        if (size > limit) throw new Error();
        chunks.push(value);
      }
      return JSON.parse(Buffer.concat(chunks).toString("utf8"));
    } catch { await reader.cancel().catch(() => {}); throw new Error("Omni returned an unreadable response; submission may be uncertain"); }
  }
  async function submit(options: OmniSubmitOptions) {
    const files = paths(options.budgetFile, options.requestId), a = prepareOmniRequest(options);
    const entry = readLedger(files.budget).entries.find(e => e.id === options.requestId);
    if (entry) {
      if (entry.category !== "google-omni" || entry.fingerprint !== a.fingerprint) throw new Error("Request ID reused with changed content or provider");
      const saved = savedAttempt(files.budget, options.requestId);
      const operationName = entry.operationName ?? saved.journal.operationName;
      if (operationName) {
        omniInteractionId(operationName);
        if (!entry.operationName) updateSpend(files.budget, options.requestId, { status: "submitted", operationName, model: OMNI_MODEL,
          evidence: "Recovered interaction ID from durable journal; no POST" });
        return { provider: "google-omni", operationName, model: OMNI_MODEL };
      }
      throw new Error("Omni request already reserved without a known interaction; use recover-omni with provider evidence");
    }
    if (a.parent && (!Number.isFinite(Date.parse(a.parent.createdAt)) || Date.now() - Date.parse(a.parent.createdAt) >= 7 * 86400000))
      throw new Error("Omni parent interaction has expired; use the preserved video as an explicit new edit source");
    fs.mkdirSync(path.dirname(files.journal), { recursive: true });
    if (fs.existsSync(files.journal) || fs.existsSync(files.snapshot)) throw new Error("Existing Omni evidence has no matching reservation");
    reserveSpend(files.budget, { id: options.requestId, category: "google-omni", fingerprint: a.fingerprint,
      usd: a.quote.estimatedUsd, note: "Omni bounded input and output token reservation" });
    const record: Record<string, any> = { schemaVersion: 1, provider: "google-omni", requestId: options.requestId,
      fingerprint: a.fingerprint, model: OMNI_MODEL, quote: a.quote, createdAt: new Date().toISOString() };
    let operationName: string | undefined, posted = false;
    try {
      const snapshot = saveGenerationSnapshot(files.budget, { provider: "google-omni", requestId: options.requestId,
        fingerprint: a.fingerprint, prompt: options.prompt, requestedModel: options.model, model: OMNI_MODEL,
        seed: options.seed, parameters: a.parameters, sources: a.sources,
        api: { endpoint: "interactions", version: "v1beta1", location: "global" } });
      record.snapshotSha256 = snapshotHash(snapshot);
      atomicJson(files.journal, { ...record, status: "reserved" });
      const credentials = await auth(a.parent?.projectId);
      record.projectId = credentials.projectId;
      atomicJson(files.journal, { ...record, status: "reserved" });
      posted = true;
      const response = await request(credentials, "POST", undefined, a.serializedBody);
      operationName = omniInteractionId(response?.id);
      // Persist the ID before decoding any optional provider fields.
      atomicJson(files.journal, { ...record, operationName, status: "submitted" });
      updateSpend(files.budget, options.requestId, { status: "submitted", operationName, model: OMNI_MODEL, seed: options.seed });
      return { provider: "google-omni", operationName, model: OMNI_MODEL };
    } catch (error) {
      const status = operationName ? "submitted" : !posted || error instanceof OmniHttpError && error.rejected ? "failed" : "uncertain";
      const evidence = operationName ? "Provider ID received; repair local persistence before another attempt"
        : "Reservation retained; inspect saved attempt and provider records before another submission";
      try { atomicJson(files.journal, { ...record, operationName, status, evidence }); } catch { /* Preserve ledger reservation. */ }
      try { updateSpend(files.budget, options.requestId, { status, operationName, model: OMNI_MODEL, evidence }); } catch { /* Journal remains recovery evidence. */ }
      throw error;
    }
  }
  async function poll(budgetFile: string, requestId: string): Promise<OmniPollResult> {
    const a = savedAttempt(budgetFile, requestId), id = omniInteractionId(a.entry.operationName);
    const credentials = await auth(projectId(a.journal.projectId));
    let data;
    try { data = await request(credentials, "GET", id); }
    catch (e) {
      if (e instanceof OmniHttpError && e.status === 404)
        return { done: true, operationName: id, model: OMNI_MODEL, status: "unavailable",
          error: "Omni interaction not found or expired; preserve the reservation and local evidence" };
      throw e;
    }
    return interpretOmniInteraction(data, id);
  }
  async function recover(budgetFile: string, requestId: string, interactionId: string, evidence: string) {
    if (typeof evidence !== "string" || !evidence.trim()) throw new Error("Omni recovery requires evidence linking the interaction to this attempt");
    const id = omniInteractionId(interactionId), a = savedAttempt(budgetFile, requestId);
    if ((a.entry.operationName && a.entry.operationName !== id) || (a.journal.operationName && a.journal.operationName !== id)
      || readLedger(a.files.budget).entries.some(e => e.id !== requestId && e.category === "google-omni" && e.operationName === id))
      throw new Error("Omni interaction already belongs to a different attempt");
    const credentials = await auth(projectId(a.journal.projectId));
    const data = await request(credentials, "GET", id);
    if (data?.model !== OMNI_MODEL) throw new Error("Omni recovery model differs from the reserved model");
    interpretOmniInteraction(data, id);
    atomicJson(a.files.journal, { ...a.journal, operationName: id, status: "submitted", recoveredAt: new Date().toISOString(), evidence });
    updateSpend(a.files.budget, requestId, { status: "submitted", operationName: id, model: OMNI_MODEL, evidence });
    return { provider: "google-omni", operationName: id, model: OMNI_MODEL };
  }
  return { submit, poll, recover };
}
export const omniClient = createOmniClient();

export async function downloadOmniVideo(result: OmniPollResult, output: string) {
  if (!result.done || result.error || !result.video) throw new Error("No successful Omni video to save");
  const bytes = videoBytes(result.video.data);
  if (createHash("sha256").update(bytes).digest("hex") !== result.video.sha256 || bytes.length !== result.video.bytes)
    throw new Error("Omni video differs from its response hash");
  if (fs.existsSync(output)) throw new Error("Omni output already exists; refusing to overwrite");
  const tmp = `${output}.${randomUUID()}.part`;
  const fd = fs.openSync(tmp, "wx", 0o600);
  try { fs.writeFileSync(fd, bytes); fs.fsyncSync(fd); fs.linkSync(tmp, output); }
  finally { fs.closeSync(fd); fs.unlinkSync(tmp); }
}
export function verifyOmniOutput(output: string, parameters: any, expectedSha256: string) {
  if (createHash("sha256").update(fs.readFileSync(output)).digest("hex") !== expectedSha256) throw new Error("Omni incoming source changed; preserved for inspection");
  const p = spawnSync("ffprobe", ["-v", "error", "-show_streams", "-show_format", "-of", "json", output],
    { encoding: "utf8", timeout: 30_000, maxBuffer: 1024 * 1024 });
  let info;
  try { if (p.error || p.status !== 0) throw new Error(); info = JSON.parse(p.stdout); }
  catch { throw new Error("Omni output cannot be probed; preserved for inspection"); }
  const video = info.streams?.find((s: any) => s.codec_type === "video"), audio = info.streams?.some((s: any) => s.codec_type === "audio");
  const [n, d] = String(video?.avg_frame_rate).split("/").map(Number);
  const [width, height] = parameters.aspectRatio === "9:16" ? [720, 1280] : [1280, 720];
  const duration = Number(video?.duration ?? info.format?.duration);
  if (!video || !audio || video.width !== width || video.height !== height || Math.abs(n / d - 24) > .001
    || !Number.isFinite(n / d) || !Number.isFinite(duration)
    || Math.abs(duration - parameters.durationSeconds) > 1 / 24 + .001)
    throw new Error("Omni output does not match planned 720p dimensions, duration, 24 FPS or native audio; preserved for inspection");
  const decode = spawnSync("ffmpeg", ["-v", "error", "-xerror", "-i", output, "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"],
    { timeout: 60_000, maxBuffer: 1024 * 1024 });
  if (decode.error || decode.status !== 0) throw new Error("Omni output failed full decode; preserved for inspection");
}
export function reconcileOmni(budgetFile: string, requestId: string) {
  const a = savedAttempt(budgetFile, requestId), receipt = readJson(a.files.poll);
  if (!a.entry.operationName || !receipt.done || receipt.operationName !== a.entry.operationName || receipt.model !== OMNI_MODEL)
    throw new Error("Omni reconciliation requires a matching terminal usage receipt");
  const cost = omniUsageCost(receipt.usage);
  return { ...cost, entry: reconcileSpend(a.files.budget, requestId, cost.usd, cost.evidence) };
}
