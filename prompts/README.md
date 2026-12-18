# Session history

Claude Code sessions for the key parts of the build, exported with `/export-session`.

The key parts show the prompts, the replies, and what each tool was given and returned.
Long tool text is cut at 6,000 characters. Claude's private thinking is not included.
Secrets, emails and the home folder are redacted. Nothing else is edited.

Ankit worked with Claude in a project chat, so Ankit's messages appear inside the
`<cited author="user">` parts of a prompt. The text around them was added by the tool.

| Key part | File |
| --- | --- |
| Architecture decision: Ankit's full specification, the SDK research and the first design | [architecture-decision](2026-12-18-architecture-decision.md) |
| Tricky bug: the MCP SDK hid the reason a tool failed | [bug-hidden-tool-errors](2026-12-18-bug-hidden-tool-errors.md) |
| Tricky bug: an account without credit looked like a rate limit, found only with a live key | [bug-missing-credit-shown-as-rate-limit](2026-12-18-bug-missing-credit-shown-as-rate-limit.md) |
| Refactor: the app's start-up code, after the linter flagged it | [refactor-app-start-up-after-lint](2026-12-18-refactor-app-start-up-after-lint.md) |
| Refactor: replacing OpenAI with Gemini, testing it live, and fixing a wrong answer from the first model | [refactor-switch-from-openai-to-gemini](2026-12-18-refactor-switch-from-openai-to-gemini.md) |
