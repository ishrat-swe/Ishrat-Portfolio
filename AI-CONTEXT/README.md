# AI-CONTEXT: Ishrat-Portfolio

A small, English-only context cache so an AI coding agent does not have to re-read the whole codebase each time.

## Isolation rule (strict)

* This folder describes **this project only**. Never copy content, indexes or summaries from another project's
  `AI-CONTEXT/`, and never list a source path outside this project (`refresh.py` rejects it).
* When working in another project, load that project's own cache and nothing from here.

## Read order

1. `00-overview.md`, then only the topic file your task needs (listed in `index.json`).
2. `python3 AI-CONTEXT/refresh.py` before trusting a file.

## When to read the source instead

You are about to edit a file; an exact value matters (port, env var name, permission key, migration number); the topic
is reported STALE, EDITED or MISSING; or the statement is marked **Unverified**. If code and cache disagree, the code
wins: fix the cache and re-run `python3 AI-CONTEXT/refresh.py --stamp`.

## Writing rules

* English only. Dense tables over prose. Cite the source paths. Mark what you did not verify.
* No secrets, key values, passwords, account ids or `.env` content, ever.
* Put fixed instructions first and changing details last in any agent prompt that reuses these files (prompt caching).
