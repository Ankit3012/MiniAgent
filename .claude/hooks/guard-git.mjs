// PreToolUse hook: stops Claude from rewriting git history, and from committing
// without the co-author trailer. Exit code 2 blocks the call and shows the reason.
// This is a guard against mistakes, not a security boundary.
import { pathToFileURL } from 'node:url';

const GIT = String.raw`\bgit\b(?:\s+-[cC]\s+\S+|\s+--?[\w-]+(?:=\S+)?)*\s+`;
const ARGS = String.raw`[^\n;&|]*`;
const rule = (pattern, reason) => [new RegExp(GIT + pattern), reason];

const RULES = [
  rule(String.raw`merge\b${ARGS}\s--squash\b`, 'squash merges hide the real commits'),
  rule(String.raw`rebase\b`, 'rebase rewrites commits'),
  rule(String.raw`(?:filter-branch|filter-repo)\b`, 'filtering rewrites commits'),
  rule(String.raw`commit\b${ARGS}\s--amend\b`, 'amend replaces a commit, so add a new one'),
  rule(String.raw`reset\b${ARGS}\s--hard\b`, 'a hard reset discards work'),
  rule(String.raw`push\b${ARGS}\s(?:--force\S*|-\w*f\w*|\+\S+)(?=\s|$)`, 'force-push replaces published history'),
  rule(String.raw`(?:commit|push)\b${ARGS}\s--no-verify\b`, 'do not skip checks'),
];

const COMMIT_WITH_MESSAGE = new RegExp(GIT + String.raw`commit\b${ARGS}\s(?:-\w*m|--message)`);

// Remove quoted text and heredoc bodies, so a message that mentions "rebase" is fine.
function withoutText(command) {
  return command
    .replace(/<<-?\s*(['"]?)(\w+)\1[\s\S]*?\n\s*\2(?=\W|$)/g, ' ')
    .replace(/@(['"])\r?\n[\s\S]*?\n\1@/g, ' TEXT ')
    .replace(/'[^']*'|"(?:\\.|[^"\\])*"/g, 'TEXT');
}

export function check(command) {
  const bare = withoutText(command);
  for (const [pattern, reason] of RULES) {
    if (pattern.test(bare)) return reason;
  }
  if (COMMIT_WITH_MESSAGE.test(bare) && !/Co-Authored-By:\s*Claude/i.test(command)) {
    return 'commits made by Claude need a "Co-Authored-By: Claude" trailer';
  }
  return null;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  let input = '';
  for await (const chunk of process.stdin) input += chunk;
  const reason = check(JSON.parse(input).tool_input?.command ?? '');
  if (reason) {
    console.error(`Blocked by guard-git: ${reason}. See "Git rules" in AGENTS.md.`);
    process.exit(2);
  }
}
