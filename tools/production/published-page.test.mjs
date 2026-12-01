import assert from 'node:assert/strict';
import test from 'node:test';
import { compareDescription, parsePage, videoId } from './published-page.mjs';

const page = '<script>var ytInitialPlayerResponse = {"videoDetails":{"videoId":"abcDEF12345","title":"A \\"Quoted\\" Film","lengthSeconds":"27","shortDescription":"First line.\\n\\n===\\n\\nCredits\\n\\nhttps://example.invalid/repo"},"microformat":{"publishDate":"2026-01-02T03:04:05-08:00"}};</script>';

test('reads title, description, date and length from an embedded player response', () => {
  const parsed = parsePage(page);
  assert.equal(parsed.title, 'A "Quoted" Film');
  assert.equal(parsed.lengthSeconds, 27);
  assert.equal(parsed.publishDate, '2026-01-02T03:04:05-08:00');
  assert.equal(parsed.description, 'First line.\n\n===\n\nCredits\n\nhttps://example.invalid/repo');
});

test('a page without the player response is reported as not recovered', () => {
  const parsed = parsePage('<title>A Film - YouTube</title>');
  assert.equal(parsed.description, null);
  assert.equal(compareDescription(parsed.description, 'TITLE\n\nBody'), 'not-recovered');
});

test('the canonical file may open with the title paragraph', () => {
  const published = 'First line.\n\nCredits';
  assert.equal(compareDescription(published, 'First line.\n\nCredits\n'), 'equal');
  assert.equal(compareDescription(published, 'A FILM\n\nFirst line.  \r\n\r\nCredits\n'), 'equal-after-title');
  assert.equal(compareDescription(published, 'A FILM\n\nAn older draft.\n\nCredits\n'), 'differs');
});

test('accepts watch, short and shortened links and refuses others', () => {
  assert.equal(videoId('https://youtube.com/shorts/abcDEF12345'), 'abcDEF12345');
  assert.equal(videoId('https://www.youtube.com/watch?v=abcDEF12345'), 'abcDEF12345');
  assert.equal(videoId('https://youtu.be/abcDEF12345'), 'abcDEF12345');
  assert.throws(() => videoId('http://youtube.com/shorts/abcDEF12345'));
  assert.throws(() => videoId('https://example.invalid/watch?v=abcDEF12345'));
});
