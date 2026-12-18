// Run with: node --test .claude/hooks/guard-git.test.mjs
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { check } from './guard-git.mjs';

const TRAILER = 'Co-Authored-By: Claude <noreply@anthropic.com>';

const blocked = [
  'git merge --squash feature',
  'git rebase -i HEAD~3',
  'git add . && git commit --amend --no-edit',
  'git reset --hard HEAD~1',
  'git push --force origin master',
  'git push --force-with-lease',
  'git push -f',
  'git push origin +master',
  'git -C backend push -uf origin master',
  'git commit --no-verify -F message.txt',
  'git commit -m "Add health endpoint"',
  'git commit -am "Add health endpoint"',
];

const allowed = [
  'git status',
  'git push -u origin master',
  'git push origin fix-form',
  'git reset HEAD file.txt',
  'git merge feature',
  'npm run build --force',
  `git commit -m "Explain why we never rebase or use git push --force" -m "${TRAILER}"`,
  `git commit -F - <<'EOF'\nStop git rebase\n\n${TRAILER}\nEOF`,
  `git commit -m "$(cat <<'EOF'\nDon't git rebase\n\n${TRAILER}\nEOF\n)"`,
  `git commit -m @'\nDon't git rebase\n\n${TRAILER}\n'@`,
];

for (const command of blocked) test(`blocks: ${command}`, () => assert.ok(check(command)));
for (const command of allowed) test(`allows: ${command}`, () => assert.equal(check(command), null));

test('hook process exits 2 when blocked and 0 when allowed', () => {
  const run = (command) =>
    spawnSync(process.execPath, [fileURLToPath(new URL('./guard-git.mjs', import.meta.url))], {
      input: JSON.stringify({ tool_input: { command } }),
      encoding: 'utf8',
    });
  const bad = run('git push --force');
  assert.equal(bad.status, 2);
  assert.match(bad.stderr, /guard-git/);
  assert.equal(run('git status').status, 0);
});
