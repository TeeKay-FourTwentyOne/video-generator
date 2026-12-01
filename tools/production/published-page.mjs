#!/usr/bin/env node
// Read a published YouTube page and compare its description with the project's
// canonical description file. Evidence for `public-page-verified`; read-only.
//
//   node tools/production/published-page.mjs PROJECT_ID [--url=URL] [--html=SAVED_PAGE]
//
// The request carries only the public video URL and a generic browser client
// string. Nothing is written; record the printed facts in production.json by hand.
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const CLIENT = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36';

function jsonString(html, key) {
  const m = html.match(new RegExp(`"${key}":"((?:[^"\\\\]|\\\\.)*)"`));
  return m ? JSON.parse(`"${m[1]}"`) : null;
}

export function videoId(url) {
  const u = new URL(url);
  if (u.protocol !== 'https:') throw new Error('Publication URL must be HTTPS');
  const host = u.hostname.replace(/^www\./, '');
  let id = null;
  if (host === 'youtu.be') id = u.pathname.slice(1);
  else if (host === 'youtube.com' || host === 'm.youtube.com') {
    id = u.pathname.startsWith('/shorts/') ? u.pathname.split('/')[2] : u.searchParams.get('v');
  }
  if (!id || !/^[A-Za-z0-9_-]{6,20}$/.test(id)) throw new Error('Not a recognizable YouTube video URL');
  return id;
}

export function parsePage(html) {
  const title = (html.match(/"title":"((?:[^"\\]|\\.)*)","lengthSeconds"/) || [])[1];
  const length = jsonString(html, 'lengthSeconds');
  return {
    title: title === undefined ? null : JSON.parse(`"${title}"`),
    description: jsonString(html, 'shortDescription'),
    publishDate: jsonString(html, 'publishDate'),
    lengthSeconds: length === null ? null : Number(length),
  };
}

const normalize = text => text.replace(/\r\n/g, '\n').split('\n').map(l => l.trimEnd()).join('\n').trim();

// The canonical file opens with the title as its own paragraph; the platform
// carries the title in a separate field, so both shapes count as a match.
export function compareDescription(pageText, fileText) {
  if (pageText === null) return 'not-recovered';
  const page = normalize(pageText);
  const file = normalize(fileText);
  if (page === file) return 'equal';
  const firstBreak = file.indexOf('\n\n');
  if (firstBreak > 0 && page === file.slice(firstBreak).trim()) return 'equal-after-title';
  return 'differs';
}

async function main(argv) {
  const projectId = argv.find(a => !a.startsWith('--'));
  const option = name => (argv.find(a => a.startsWith(`--${name}=`)) || '').split('=').slice(1).join('=') || null;
  if (!projectId) throw new Error('Usage: published-page.mjs PROJECT_ID [--url=URL] [--html=SAVED_PAGE]');
  const record = JSON.parse(readFileSync(resolve('briefs', projectId, 'production.json'), 'utf8'));
  const url = option('url') || record.publication?.url;
  if (!url) throw new Error('No publication URL in the record; pass --url=');
  const id = videoId(url);
  let html;
  if (option('html')) html = readFileSync(resolve(option('html')), 'utf8');
  else {
    const response = await fetch(`https://www.youtube.com/watch?v=${id}`, {
      headers: { 'user-agent': CLIENT, 'accept-language': 'en-US,en;q=0.9' },
    });
    if (!response.ok) throw new Error(`Page request failed with HTTP ${response.status}`);
    html = await response.text();
  }
  const page = parsePage(html);
  const out = {
    projectId, videoId: id, title: page.title, publishDate: page.publishDate, lengthSeconds: page.lengthSeconds,
    pageDescriptionSha256: page.description === null ? null : createHash('sha256').update(page.description).digest('hex'),
    description: 'no-canonical-file',
  };
  if (record.descriptionPath) out.description = compareDescription(page.description, readFileSync(resolve(record.descriptionPath), 'utf8'));
  console.log(JSON.stringify(out, null, 2));
  if (out.description === 'differs') {
    console.error('Published description differs from the canonical file. The published text follows; update the file from it, not the reverse.\n');
    console.error(page.description);
    process.exitCode = 2;
  } else if (out.description === 'not-recovered') process.exitCode = 3;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main(process.argv.slice(2)).catch(error => { console.error(error.message); process.exitCode = 1; });
}
