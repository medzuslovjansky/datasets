#!/usr/bin/env node
// CirrusSearch dump of isvwiki on stdin -> data/corpus.jsonl, one article per line
import assert from 'node:assert/strict';
import fs from 'node:fs';
import readline from 'node:readline';

/** The article of a CirrusSearch document, or undefined for bulk headers, redirect pages and other namespaces. */
export function article(d) {
  if (d.page_type !== 'primary' || d.namespace !== 0) return undefined;
  return {
    page_id: d.page_id,
    qid: d.wikibase_item ?? null,
    title: d.title,
    redirects: (d.redirect ?? []).map((r) => r.title),
    categories: d.category ?? [],
    timestamp: d.timestamp,
    text: d.text,
  };
}

if (process.argv[2] === 'demo') {
  assert.equal(article({ index: { _id: '1' } }), undefined);
  assert.equal(article({ page_type: 'primary', namespace: 1, title: 'Talk' }), undefined);
  assert.deepEqual(article({ page_type: 'primary', namespace: 0, page_id: 7, title: 'A', text: 't', timestamp: 'x' }), {
    page_id: 7, qid: null, title: 'A', redirects: [], categories: [], timestamp: 'x', text: 't',
  });
  console.log('ok');
} else {
  const articles = [];
  for await (const line of readline.createInterface({ input: process.stdin })) {
    const a = article(JSON.parse(line));
    if (a) articles.push(a);
  }
  articles.sort((a, b) => a.page_id - b.page_id);
  fs.writeFileSync('data/corpus.jsonl', articles.map((a) => JSON.stringify(a)).join('\n') + '\n');
  console.error(`${articles.length} articles`);
}
