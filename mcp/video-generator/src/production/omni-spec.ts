/** Google Cloud Omni 1.2 Flash, checked 2026-12-01. Native 720p only.
 * docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/omni-1-2-flash
 * cloud.google.com/model-garden/pricing#gemini-omni
 * max_output_tokens includes thinking: .../models/thinking#token-limits
 */
import fs from "node:fs";
import path from "node:path";
import { createHash } from "node:crypto";
import { spawnSync } from "node:child_process";
import { resolvePath } from "../utils/paths.js";

export const OMNI_MODEL = "gemini-omni-1.2-flash";
export const OMNI_INPUT_TOKEN_LIMIT = 131072;
export const OMNI_OUTPUT_TOKEN_LIMIT = 260640;
export const OMNI_MAX_BODY_BYTES = 64_000_000;
export const OMNI_MAX_VIDEO_BYTES = 64 * 1024 * 1024;
export interface OmniSpec {
  provider?: "google-omni"; model?: string; prompt: string;
  durationSeconds?: number; aspectRatio?: string; resolution?: string; generateAudio?: boolean;
  seed?: number; maxOutputTokens?: number; mode?: string;
  firstFramePath?: string; lastFramePath?: string; referenceImagePaths?: string[];
  referenceVideoPaths?: string[]; sourceVideoPath?: string; previousRequestId?: string;
}
const fields = new Set(["provider", "model", "prompt", "durationSeconds", "aspectRatio", "resolution", "generateAudio",
  "seed", "maxOutputTokens", "mode", "firstFramePath", "lastFramePath", "referenceImagePaths", "referenceVideoPaths",
  "sourceVideoPath", "previousRequestId", "budgetFile", "requestId"]);
export function omniRequestId(value: unknown): string {
  if (typeof value !== "string" || !/^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$/.test(value))
    throw new Error("Omni requires a stable local request ID");
  return value;
}
export function omniInteractionId(value: unknown): string {
  if (typeof value !== "string" || !/^[A-Za-z0-9_-]{1,1024}$/.test(value)) throw new Error("Invalid Omni interaction ID");
  return value;
}
export function qualifyOmni(options: OmniSpec) {
  if (!options || typeof options !== "object") throw new Error("Omni request must be an object");
  for (const key of Object.keys(options)) if (!fields.has(key)) throw new Error("Unsupported Omni control");
  if (options.provider !== undefined && options.provider !== "google-omni") throw new Error("Omni requires provider: google-omni");
  if (options.model !== undefined && options.model !== OMNI_MODEL) throw new Error("Use the qualified gemini-omni-1.2-flash model");
  if (typeof options.prompt !== "string" || !options.prompt.trim() || Buffer.byteLength(options.prompt) > 64_000)
    throw new Error("Omni needs a nonempty prompt of at most 64000 UTF-8 bytes");
  for (const key of ["firstFramePath", "lastFramePath", "sourceVideoPath"] as const)
    if (options[key] !== undefined && (typeof options[key] !== "string" || !options[key]!.trim()))
      throw new Error("Omni media paths must be nonempty local paths");
  for (const key of ["referenceImagePaths", "referenceVideoPaths"] as const)
    if (options[key] !== undefined && (!Array.isArray(options[key]) || options[key]!.some(p => typeof p !== "string" || !p.trim())))
      throw new Error("Omni references must be arrays of local paths");
  if (options.previousRequestId !== undefined) omniRequestId(options.previousRequestId);
  const images = options.referenceImagePaths?.length ?? 0, videos = options.referenceVideoPaths?.length ?? 0;
  const editing = options.sourceVideoPath !== undefined || options.previousRequestId !== undefined;
  if (options.sourceVideoPath && options.previousRequestId) throw new Error("Choose an uploaded video or a previous request, not both");
  if (editing && (options.firstFramePath || options.lastFramePath || videos || images > 2))
    throw new Error("Omni edits permit at most two reference images and no frame anchors or reference videos");
  if ((options.firstFramePath || options.lastFramePath) && (images || videos))
    throw new Error("Omni frame anchors cannot be mixed with reference media");
  if (options.lastFramePath && !options.firstFramePath) throw new Error("Omni last frame requires a first frame");
  const durationSeconds = options.durationSeconds ?? 8;
  if (!Number.isInteger(durationSeconds) || durationSeconds < 3 || durationSeconds > (options.lastFramePath ? 10 : 15))
    throw new Error("Omni duration must be a whole 3–15 seconds, or 3–10 with first/last frames");
  if (images > 6 || videos > (durationSeconds > 10 ? 1 : 3)) throw new Error("Omni reference count exceeds the duration-specific limit");
  const aspectRatio = options.aspectRatio ?? "9:16";
  if (!["9:16", "16:9"].includes(aspectRatio)) throw new Error("Omni supports 9:16 and 16:9");
  if (options.resolution !== undefined && options.resolution !== "720p") throw new Error("This Omni adapter supports native 720p only");
  if (options.generateAudio !== undefined && options.generateAudio !== true) throw new Error("Omni includes native audio; there is no silent-generation switch");
  if (options.seed !== undefined && (!Number.isInteger(options.seed) || options.seed < 0 || options.seed > 4294967295))
    throw new Error("Omni seed must be an unsigned 32-bit integer");
  const mode = editing ? "edit" : options.firstFramePath ? "image-to-video" : images || videos ? "reference-to-video" : "text-to-video";
  if (options.mode !== undefined && options.mode !== mode) throw new Error("Omni mode does not match the supplied inputs; extension/upscaling are not enabled");
  const expectedVideoTokens = durationSeconds * 5792;
  const maxOutputTokens = options.maxOutputTokens ?? expectedVideoTokens + 8192;
  if (!Number.isInteger(maxOutputTokens) || maxOutputTokens < expectedVideoTokens + 1024 || maxOutputTokens > OMNI_OUTPUT_TOKEN_LIMIT)
    throw new Error("Omni output-token cap must leave headroom above the video tokens and fit the model limit");
  // Reserve the FULL input context (including server-side history), and every capped
  // output token at the more expensive video rate. No uploads or GCS writes are used.
  const reservationMicros = Math.ceil(OMNI_INPUT_TOKEN_LIMIT * 1.5 + maxOutputTokens * 12);
  return { modelId: OMNI_MODEL, mode, durationSeconds, aspectRatio, resolution: "720p", generateAudio: true,
    seed: options.seed, maxOutputTokens, inputTokenLimit: OMNI_INPUT_TOKEN_LIMIT, expectedVideoTokens,
    videoOutputEstimateUsd: expectedVideoTokens * 12 / 1e6,
    estimatedUsd: reservationMicros / 1e6, reservationMicros, pricingChecked: "2026-12-01",
    quoteBasis: "Full input context plus capped output at highest modality rate; excludes tax" };
}
export interface OmniSource {
  role: string; sha256: string; bytes: number; mimeType: string;
  width?: number; height?: number; durationSeconds?: number;
}
export interface OmniParent {
  requestId: string; interactionId: string; projectId: string; snapshotSha256: string;
  createdAt: string; source: OmniSource;
}

/** Prepare, inspect and hash exactly the media bytes sent; never upload to a public URL. */
export function prepareOmniMedia(options: OmniSpec, parent?: OmniParent) {
  const quote = qualifyOmni(options);
  if (!!options.previousRequestId !== !!parent) throw new Error("Omni conversational editing needs a verified local parent receipt");
  const inputs: Array<{ filename: string; role: string; kind: "image" | "video"; instruction: string }> = [];
  if (options.firstFramePath) inputs.push({ filename: options.firstFramePath, role: "first_frame", kind: "image", instruction: "Use the next image as the first frame." });
  if (options.lastFramePath) inputs.push({ filename: options.lastFramePath, role: "last_frame", kind: "image", instruction: "Use the next image as the last frame." });
  if (options.sourceVideoPath) inputs.push({ filename: options.sourceVideoPath, role: "edit_video", kind: "video", instruction: "Edit the next video according to the prompt." });
  for (const filename of options.referenceImagePaths ?? []) inputs.push({ filename, role: "reference_image", kind: "image", instruction: "Use the next image as a visual reference." });
  for (const filename of options.referenceVideoPaths ?? []) inputs.push({ filename, role: "reference_video", kind: "video", instruction: "Use the next video as a visual reference." });
  const input: Array<Record<string, unknown>> = [{ type: "text", text: options.prompt }];
  const sources: OmniSource[] = parent ? [parent.source] : [];
  let bodyBytes = Buffer.byteLength(options.prompt) + 4096;
  for (const media of inputs) {
    const filename = resolvePath(media.filename);
    const formats: Record<string, [string, string[]]> = { ".png": ["image/png", ["png"]],
      ".jpg": ["image/jpeg", ["mjpeg"]], ".jpeg": ["image/jpeg", ["mjpeg"]], ".webp": ["image/webp", ["webp"]],
      ".mp4": ["video/mp4", ["h264", "hevc"]] };
    const format = formats[path.extname(filename).toLowerCase()];
    if (!format || !format[0].startsWith(media.kind + "/")) throw new Error("Omni inputs must be PNG/JPEG/WebP stills or H.264/H.265 MP4 videos");
    let stat, bytes: Buffer, info: any;
    try {
      stat = fs.statSync(filename);
      if (!stat.isFile() || !stat.size || stat.size > 20_000_000) throw new Error();
      bodyBytes += Math.ceil(stat.size / 3) * 4;
      if (bodyBytes > OMNI_MAX_BODY_BYTES) throw new Error();
      const probe = spawnSync("ffprobe", ["-v", "error", "-show_streams", "-show_format", "-of", "json", filename],
        { encoding: "utf8", timeout: 30_000, maxBuffer: 1024 * 1024 });
      if (probe.error || probe.status !== 0) throw new Error();
      info = JSON.parse(probe.stdout);
      bytes = fs.readFileSync(filename);
      const after = fs.statSync(filename);
      if (bytes.length !== stat.size || after.mtimeMs !== stat.mtimeMs || after.ino !== stat.ino) throw new Error();
    } catch { throw new Error("Omni input unreadable, changed, invalid, or too large (20 MB/file, 64 MB request)"); }
    const stream = info.streams?.find((s: any) => s.codec_type === "video");
    if (!stream || !format[1].includes(stream.codec_name) || ![stream.width, stream.height].every(n => Number.isInteger(n) && n >= 256 && n <= 4096))
      throw new Error("Omni input needs matching encoding and dimensions between 256 and 4096");
    const [w, h] = quote.aspectRatio.split(":").map(Number);
    if (["first_frame", "last_frame", "edit_video"].includes(media.role) && stream.width * h !== stream.height * w)
      throw new Error("Omni anchors and edit sources must match the planned aspect ratio; crop explicitly first");
    const durationSeconds = media.kind === "video" ? Number(info.format?.duration ?? stream.duration) : undefined;
    if (media.kind === "video" && (!Number.isFinite(durationSeconds) || durationSeconds! <= 0
      || durationSeconds! > (media.role === "reference_video" ? 3 : 15) + 0.001)) throw new Error("Omni reference videos must fit 3 seconds and edit videos 15 seconds");
    if (media.role === "edit_video" && Math.abs(durationSeconds! - quote.durationSeconds) > 1 / 24)
      throw new Error("Omni edit duration must match the source video");
    sources.push({ role: media.role, sha256: createHash("sha256").update(bytes).digest("hex"), bytes: bytes.length,
      mimeType: format[0], width: stream.width, height: stream.height, ...(durationSeconds === undefined ? {} : { durationSeconds }) });
    input.push({ type: "text", text: media.instruction }, { type: media.kind, mime_type: format[0], data: bytes.toString("base64") });
  }
  const parameters = { durationSeconds: quote.durationSeconds, aspectRatio: quote.aspectRatio, resolution: quote.resolution,
    generateAudio: true, mode: quote.mode, maxOutputTokens: quote.maxOutputTokens, inputTokenLimit: quote.inputTokenLimit,
    background: true, store: true, stream: false, delivery: "inline",
    mediaInstructions: inputs.map(i => i.instruction), ...(parent ? { parent } : {}) };
  const body = { model: OMNI_MODEL, background: true, store: true, stream: false, input,
    ...(parent ? { previous_interaction_id: parent.interactionId } : {}),
    response_format: [{ type: "video", delivery: "inline", aspect_ratio: quote.aspectRatio, resolution: quote.resolution, duration: `${quote.durationSeconds}s` }],
    generation_config: { max_output_tokens: quote.maxOutputTokens, ...(options.seed === undefined ? {} : { seed: options.seed }),
      video_config: { task: quote.mode.replaceAll("-", "_") } } };
  const serializedBody = JSON.stringify(body);
  if (Buffer.byteLength(serializedBody) > OMNI_MAX_BODY_BYTES) throw new Error("Omni inline request exceeds 64 MB");
  const fingerprint = createHash("sha256").update(JSON.stringify({ provider: "google-omni", model: OMNI_MODEL,
    prompt: options.prompt, parameters, seed: options.seed ?? null, sources })).digest("hex");
  return { quote, sources, parameters, fingerprint, serializedBody, parent };
}

/** Conservative list-price reconciliation, only when complete modality accounting is present. */
export function omniUsageCost(usage: any) {
  const valid = (n: unknown) => typeof n === "number" && Number.isSafeInteger(n) && n >= 0;
  if (!usage || ![usage.total_input_tokens, usage.total_output_tokens, usage.total_thought_tokens, usage.total_tokens].every(valid)
      || !Array.isArray(usage.output_tokens_by_modality)) throw new Error("Omni usage is incomplete; retain the reservation");
  const counts: Record<string, number> = {};
  for (const row of usage.output_tokens_by_modality) {
    if (!row || !["video", "text"].includes(row.modality) || Object.hasOwn(counts, row.modality) || !valid(row.tokens))
      throw new Error("Omni usage has unsupported or duplicate output modalities; inspect evidence");
    counts[row.modality] = row.tokens;
  }
  const output = (counts.video ?? 0) + (counts.text ?? 0);
  if (output !== usage.total_output_tokens || usage.total_tokens !== usage.total_input_tokens + output + usage.total_thought_tokens
    || (usage.total_tool_use_tokens !== undefined && usage.total_tool_use_tokens !== 0))
    throw new Error("Omni usage totals do not reconcile; retain the reservation");
  const usd = Math.ceil(usage.total_input_tokens * 1.5 + (counts.video ?? 0) * 12 + ((counts.text ?? 0) + usage.total_thought_tokens) * 9) / 1e6;
  return { usd, evidence: "Saved Omni input/video/text/thought token counts at 2026-12-01 standard list rates; excludes tax, not an invoice" };
}
