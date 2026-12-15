/** Never let a legacy SDK choose a model implicitly. */
export function legacyClaudeModel(): string {
  const model = process.env.VIDEO_CLAUDE_MODEL;
  if (!model || /sonnet/i.test(model) || !/^claude-(opus|haiku)-[a-z0-9-]+$/.test(model)) {
    throw new Error("Sonnet and implicit Claude models are disabled. Perform production review in-session.");
  }
  return model;
}
