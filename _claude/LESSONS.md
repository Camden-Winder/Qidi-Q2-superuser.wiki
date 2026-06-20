# Lessons Learned — Qidi Q2 Superuser Wiki

## [W001] GitHub Wiki sidebar is flat — subfolders are invisible
- **Category:** gotcha
- **Context:** wiki repo structure
> GitHub Wiki only renders root-level `.md` files in the sidebar navigation.
> Files inside any subfolder (including `_claude/`) never appear in the wiki UI.
> This is intentional for `_claude/` — use it to keep session tooling out of end-user view.

## [W002] `_claude/` is obscurity, not security
- **Category:** gotcha
- **Context:** wiki repo structure
> The `_claude/` folder is not access-controlled. Anyone who clones the wiki repo
> (`git clone https://github.com/Camden-Winder/Qidi-Q2-superuser.wiki.git`) can read it.
> Do not store secrets, tokens, or private information here.

## [W003] Wiki page URLs drop `.md` — both forms work in source
- **Category:** pattern
- **Context:** internal linking
> GitHub Wiki URLs omit the `.md` extension (e.g. `/wiki/SSH-Guide`).
> In wiki source, both `[text](SSH-Guide)` and `[text](SSH-Guide.md)` resolve correctly.
> Prefer `PageName.md` in source for clarity and editor compatibility.

## [W004] `WIKI_VERSION` lives as an HTML comment on line 1 of `Home.md`
- **Category:** pattern
- **Context:** versioning
> Format: `<!-- WIKI_VERSION: Wiki-RC1.XX -->`
> Bump the minor on every session that touches wiki files.
> Bump the major only for a structural overhaul.
> Always update this at the end of the session — never mid-session.
