// Run from the repository root. CI installs parser dependencies beside this script in a temporary directory.
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import jsdom from 'jsdom';

// DOMPurify needs a window at import time. Keep the document empty and scripting disabled.
const { window } = new jsdom.JSDOM();
globalThis.window = window;
globalThis.document = window.document;
const { default: mermaid } = await import('mermaid');
mermaid.initialize({ startOnLoad: false, securityLevel: 'strict' });

const pages = ['README.md', 'PUBLIC_SYNC.md', ...readdirSync('docs', { recursive: true, withFileTypes: true })
  .filter(entry => entry.isFile() && entry.name.endsWith('.md'))
  .map(entry => join(entry.parentPath, entry.name)).sort()];

let count = 0, failures = 0;
function problem(file, line, message) {
  console.error(file + ':' + line + ': ' + String(message).replace(/\s+/g, ' ').slice(0, 400));
  failures++;
}

for (const file of pages) {
  const lines = readFileSync(file, 'utf8').split(/\r?\n/);
  for (let i = 0; i < lines.length; i++) {
    // Skip entire non-diagram fences, including examples containing shorter fences.
    const open = lines[i].match(/^ {0,3}(\x60{3,}|~{3,})(.*)$/);
    if (!open) continue;
    const [, fence, info] = open;
    const start = i;
    const end = new RegExp('^ {0,3}' + fence[0] + '{' + fence.length + ',}[ \\t]*$');
    while (++i < lines.length && !end.test(lines[i])) {}
    if (!/^mermaid(?:\s|$)/i.test(info.trim())) continue;
    count++;
    if (i === lines.length) {
      problem(file, start + 1, 'Unclosed Mermaid fence');
      continue;
    }
    try {
      await mermaid.parse(lines.slice(start + 1, i).join('\n'));
    } catch (error) {
      problem(file, start + 1, error.message ?? error);
    }
  }
}
window.close();
console.log('Mermaid blocks checked: ' + count + ', failures: ' + failures);
if (!count || failures) process.exitCode = 1;
