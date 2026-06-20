**⚠ PERMISSION REQUIRED — Claude must not create or populate a session brief unless the user has explicitly granted permission in this session. Asking "should I write the brief?" and proceeding on any non-explicit or ambiguous response is not permitted. The user must clearly say yes before any brief file is written.**

---

# Wiki Session Brief Template

Use this file as the starting point for each wiki session brief. Fill in the Goal, Background, Tasks, Pages to Change, and Version sections before handing off.

---

## Goal
[One sentence describing what this session accomplishes.]

## Background
[Why this change is being made. Reference the current WIKI_VERSION. Note any relevant context from `_claude/HANDOFF.md` or `_claude/LESSONS.md`.]

**WIKI_VERSION** lives as `<!-- WIKI_VERSION: Wiki-RC1.XX -->` on line 1 of `Home.md`. Bump the minor at the end of every session.

## Tasks
[Numbered list of discrete tasks. Each task should be a single, testable change.]

1. ...
2. ...

## Pages to Change
| Page | Change |
|------|--------|
| `Home.md` | [description] |

## Pages NOT to Change
| Page | Reason |
|------|--------|
| [page] | Out of scope |

## Version
```
Bump WIKI_VERSION to Wiki-RC1.XX.
```

---

## Rules (apply every session)

1. **Wiki repo only.** All changes go in `Qidi-Q2-superuser.wiki/`. If a task requires touching the main repo (`Qidi-Q2-superuser/`), flag it immediately and do not proceed without explicit user confirmation.
2. **`_claude/` is for tooling only.** No user-facing content goes in `_claude/`. No secrets.
3. **Bump `WIKI_VERSION`** at the end of every session that modifies wiki files.
4. **Update `_claude/HANDOFF.md`** in the same commit — add a new entry at top.
5. **No startup lint required** — wiki files are Markdown only; no shell or JSON validation needed.
6. **Push directly to `master`** — the wiki repo has no PR workflow.
