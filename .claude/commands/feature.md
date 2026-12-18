---
description: Plan and build one feature in small, tested steps
argument-hint: <what to build>
---

Build this feature: $ARGUMENTS

1. Read `CLAUDE.md` and the code this touches. If the product goal is still undecided, stop and ask.
2. Give a short plan: files to change, API shape, tests, and any choice that is Ankit's to make. Wait for agreement.
3. Look up unfamiliar library APIs with the `context7` MCP server.
4. Build one step at a time. Run the tests after each step and commit it as `/commit` describes.
5. Check UI changes in the browser with the `playwright` MCP server.
6. Have the `code-reviewer` subagent review the diff. Fix real findings in a new commit.
7. Say what works, what you ran to check it, and what is left.
