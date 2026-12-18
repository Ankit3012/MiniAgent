// Turns a Claude Code session for this project into readable Markdown.
//   node .claude/scripts/export-session.mjs --list
//   node .claude/scripts/export-session.mjs <session-id> <title> [output-dir]
// Keeps prompts, replies and the name of each tool call. Leaves out tool output and
// thinking, and redacts common secrets, emails and the home folder.
// Always read the result before committing it.
import { existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';

const sessionsDir = join(homedir(), '.claude', 'projects', process.cwd().replace(/[^a-zA-Z0-9]/g, '-'));

function redact(text) {
  return text
    .replaceAll(homedir(), '~')
    .replaceAll(homedir().replaceAll('\\', '/'), '~')
    .replace(/\b(?:sk|pk|ghp|gho|github_pat|xox[a-z]|AIza)[-_A-Za-z0-9]{16,}/g, '[REDACTED KEY]')
    .replace(/\b(\w*(?:API_?KEY|SECRET|TOKEN|PASSWORD))(\s*[=:]\s*)\S+/gi, '$1$2[REDACTED]')
    .replace(/[\w.+-]+@(?!anthropic\.com)[\w-]+\.[\w.-]*\w/g, '[EMAIL]');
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

function toBlocks(entry) {
  const { content } = entry.message;
  const parts = typeof content === 'string' ? [{ type: 'text', text: content }] : (content ?? []);
  return parts.flatMap((part) => {
    if (part.type === 'text') {
      const text = part.text.replace(/<system-reminder>[\s\S]*?<\/system-reminder>/g, '').trim();
      return text ? [text] : [];
    }
    if (part.type === 'tool_use') {
      const detail = part.input?.description ?? part.input?.file_path ?? '';
      return [`> Tool: ${part.name}${detail ? ` (${detail})` : ''}`];
    }
    return [];
  });
}

function list() {
  for (const file of readdirSync(sessionsDir).filter((f) => f.endsWith('.jsonl'))) {
    const id = file.slice(0, -'.jsonl'.length);
    const first = readEntries(id).find((e) => e.type === 'user' && toBlocks(e).length);
    const preview = first ? redact(toBlocks(first)[0]).replace(/\s+/g, ' ').slice(0, 80) : '(no prompts)';
    console.log(`${id}  ${statSync(join(sessionsDir, file)).mtime.toISOString()}  ${preview}`);
  }
}

function exportSession(id, title, outDir) {
  const entries = readEntries(id);
  const models = [...new Set(entries.map((e) => e.message.model).filter((m) => m && !m.startsWith('<')))];
  const started = entries.find((e) => e.timestamp)?.timestamp ?? 'unknown';
  const lines = [`# ${title}`, '', `- Session: ${id}`, `- Started: ${started}`, `- Models: ${models.join(', ') || 'unknown'}`, ''];
  let speaker = '';
  for (const entry of entries) {
    const blocks = toBlocks(entry);
    if (!blocks.length) continue;
    const next = entry.type === 'user' ? 'Prompt' : 'Claude';
    if (next !== speaker || next === 'Prompt') lines.push(`## ${next}`, '');
    speaker = next;
    lines.push(...blocks.flatMap((b) => [b, '']));
  }
  const slug = title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const target = join(outDir, `${started.slice(0, 10)}-${slug}.md`);
  if (existsSync(target)) throw new Error(`${target} already exists. Choose another title.`);
  mkdirSync(outDir, { recursive: true });
  writeFileSync(target, redact(lines.join('\n')));
  console.log(target);
}

const [id, title, outDir = 'prompts'] = process.argv.slice(2);
if (id === '--list') list();
else if (id && title) exportSession(id, title, outDir);
else {
  console.error('Usage: export-session.mjs --list | <session-id> <title> [output-dir]');
  process.exit(1);
}
