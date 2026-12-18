// Turns a Claude Code session for this project into readable Markdown.
//   node .claude/scripts/export-session.mjs --list
//   node .claude/scripts/export-session.mjs <session-id> <title> [options]
// Options:
//   --from <time> --to <time>  export only this part, with ISO times such as 2026-12-18T17:20Z
//   --full                     also show what each tool was given and what it returned
//   --out <folder>             default: prompts
// Thinking is never included. Common secrets, emails and the home folder are redacted.
// Always read the result before committing it.
import { existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { parseArgs } from 'node:util';

const MAX_TOOL_TEXT = 6000;
const sessionsDir = join(homedir(), '.claude', 'projects', process.cwd().replace(/[^a-zA-Z0-9]/g, '-'));

function redact(text) {
  const home = homedir();
  for (const path of [home.replaceAll('\\', '\\\\'), home, home.replaceAll('\\', '/')]) {
    text = text.replaceAll(path, '~');
  }
  return text
    .replace(/\/c\/Users\/[^/\s"']+/gi, '~')
    .replace(/\b(?:sk|pk|ghp|gho|github_pat|xox[a-z]|AIza|AQ\.)[-_A-Za-z0-9]{16,}/g, '[REDACTED KEY]')
    .replace(/[\w.+-]+@(?!anthropic\.com)[\w-]+\.[a-z]{2,}(?:\.[a-z]{2,})*\b/gi, '[EMAIL]');
}

function readEntries(id) {
  return readFileSync(join(sessionsDir, `${id}.jsonl`), 'utf8')
    .split('\n')
    .filter(Boolean)
    .flatMap((line) => {
      try {
        return [JSON.parse(line)];
      } catch {
        return []; // the last line of a running session can be incomplete
      }
    })
    .filter((e) => ['user', 'assistant'].includes(e.type) && !e.isMeta && !e.isSidechain && e.message);
}

const withoutReminders = (text) =>
  text.replace(/<system-reminder\b[^>]*>[\s\S]*?<\/system-reminder\b[^>]*>/g, '').trim();

function codeBlock(text) {
  const cut = text.length > MAX_TOOL_TEXT;
  const shown = cut ? `${text.slice(0, MAX_TOOL_TEXT)}\n[${text.length - MAX_TOOL_TEXT} more characters]` : text;
  const fence = '`'.repeat(Math.max(3, ...[...shown.matchAll(/`{3,}/g)].map((m) => m[0].length + 1)));
  return `${fence}text\n${shown}\n${fence}`;
}

function toolUse({ name, input = {} }, full) {
  // In a project thread, Claude replies to the user by calling this tool.
  if (name.endsWith('__post_message')) return [input.text];
  const detail = input.description ?? input.file_path ?? '';
  const line = `> Tool: ${name}${detail ? ` (${detail})` : ''}`;
  return full ? [line, codeBlock(input.command ?? JSON.stringify(input, null, 2))] : [line];
}

function toolResult({ content }, full) {
  if (!full) return [];
  const parts = typeof content === 'string' ? [{ type: 'text', text: content }] : (content ?? []);
  const text = withoutReminders(parts.map((p) => (p.type === 'text' ? p.text : `[${p.type}]`)).join('\n'));
  return text ? ['Output:', codeBlock(text)] : [];
}

function toBlocks(entry, full = false) {
  const { content } = entry.message;
  const parts = typeof content === 'string' ? [{ type: 'text', text: content }] : (content ?? []);
  return parts.flatMap((part) => {
    if (part.type === 'text') return [withoutReminders(part.text)].filter(Boolean);
    if (part.type === 'tool_use') return toolUse(part, full);
    if (part.type === 'tool_result') return toolResult(part, full);
    return [];
  });
}

const isPrompt = (entry) =>
  entry.type === 'user' &&
  (typeof entry.message.content === 'string' || entry.message.content.some((p) => p.type === 'text'));

function list() {
  for (const file of readdirSync(sessionsDir).filter((f) => f.endsWith('.jsonl'))) {
    const id = file.slice(0, -'.jsonl'.length);
    const first = readEntries(id).find((e) => isPrompt(e) && toBlocks(e).length);
    const preview = first ? redact(toBlocks(first)[0]).replace(/\s+/g, ' ').slice(0, 80) : '(no prompts)';
    console.log(`${id}  ${statSync(join(sessionsDir, file)).mtime.toISOString()}  ${preview}`);
  }
}

function exportSession(id, title, { from, to, full, out }) {
  const all = readEntries(id);
  const after = from ? new Date(from) : new Date(0);
  const before = to ? new Date(to) : new Date(8.64e15);
  const entries = all.filter((e) => new Date(e.timestamp) >= after && new Date(e.timestamp) <= before);
  if (!entries.length) throw new Error('Nothing was said in that time range.');
  const models = [...new Set(entries.map((e) => e.message.model).filter((m) => m && !m.startsWith('<')))];
  const part = entries.length < all.length ? 'an excerpt' : 'the whole session so far';
  const lines = [
    `# ${title}`,
    '',
    `- Session: ${id} (${part})`,
    `- Time: ${entries[0].timestamp} to ${entries.at(-1).timestamp}`,
    `- Models: ${models.join(', ') || 'unknown'}`,
    '',
  ];
  let speaker = '';
  for (const entry of entries) {
    const blocks = toBlocks(entry, full);
    if (!blocks.length) continue;
    const next = isPrompt(entry) ? 'Prompt' : 'Claude';
    if (next !== speaker || next === 'Prompt') lines.push(`## ${next}`, '');
    speaker = next;
    lines.push(...blocks.flatMap((b) => [b, '']));
  }
  const slug = title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const target = join(out, `${entries[0].timestamp.slice(0, 10)}-${slug}.md`);
  if (existsSync(target)) throw new Error(`${target} already exists. Choose another title.`);
  mkdirSync(out, { recursive: true });
  writeFileSync(target, redact(lines.join('\n')));
  console.log(target);
}

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    list: { type: 'boolean' },
    from: { type: 'string' },
    to: { type: 'string' },
    full: { type: 'boolean', default: false },
    out: { type: 'string', default: 'prompts' },
  },
});
if (values.list) list();
else if (positionals.length === 2) exportSession(...positionals, values);
else {
  console.error('Usage: export-session.mjs --list | <session-id> <title> [--from t] [--to t] [--full] [--out dir]');
  process.exit(1);
}
