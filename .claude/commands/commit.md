---
description: Check the working tree and make one small commit
argument-hint: [optional note about the change]
---

Commit the current work. Note from Ankit: $ARGUMENTS

1. Read `git status` and the full diff. If it mixes purposes, split it into separate commits.
2. Stop if the diff has a secret, a `.env` file or leftover debug code.
3. Run the checks listed in `CLAUDE.md` for the parts that changed. If one fails, report it and do not commit.
4. Stage files by name. Write a short imperative subject and, when it is not obvious, a body that says why.
5. End the message with the `Co-Authored-By: Claude` trailer if Claude wrote any of the change.
6. Do not amend, squash or push.
