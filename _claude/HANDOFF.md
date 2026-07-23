# Wiki Handoff Log

Newest entries at top. Each entry covers one session's changes to the wiki repo.

---

## Wiki-RC1.16 — Section 4 redirect, after-install content, Max4 removed entirely

- `Q2-Install-Guide.md` — shrank "Section 4 — After Install" to two redirect lines pointing at `Q2-BunnyBox-HelixScreen` (option 1) and `Q2-JustFaster` (options 2/3); fixed the `(SSH-Guide.md)` link to omit the extension.
- `Q2-JustFaster.md` — full content replacement: added a "What is done" summary and an "After Install" section (disable-unnecessary-processes prompt, 01.01.02+ spinner-fix note, `FIRMWARE_RESTART`) ahead of the existing usage-tips content.
- `Q2-BunnyBox-HelixScreen.md` — full content replacement: added a "What is done?" summary and an "After Install" section (restart, Health Check, first-time MMU gear calibration with a redirect to the upstream Happy Hare calibration guide for the full walkthrough, disable-unnecessary-processes prompt, `legacy_mks`-only firmware note) ahead of the existing feature content.
- `Q2-FAQ.md` — added a new "What does 'disable unnecessary processes' do?" entry (AIO RC3.00 feature, previously undocumented); fixed the stale "Health Check (option 8)" heading to "(option 9)".
- `Q2-Troubleshooting.md` — fixed three stale "option 8" references to "option 9"; repointed the MMU-calibration link from the now-removed `Q2-Install-Guide#section-4--after-install` anchor to `Q2-BunnyBox-HelixScreen#after-install`.
- `Getting-Started.md` — fixed four internal links that included the `.md` extension (`SSH-Guide` ×2, `Printables`, `Q2-Install-Guide`) — GitHub Wiki routes `.md`-suffixed links to the raw file view instead of the rendered page (`_claude/LESSONS.md` [W003]).
- **Max4 removed entirely from the wiki:** deleted `Max4-Install-Guide.md`, `Max4-FAQ.md`, `Max4-System-Optimizations.md`, `Max4-Troubleshooting.md`. `Home.md` — dropped the Max 4 intro clause, the Max4 install-guide link, the Max4 troubleshooting link, the entire "Qidi Max 4" page-index block, and the duplicate Max4 troubleshooting reference line; bumped `WIKI_VERSION` to Wiki-RC1.16. `_Sidebar.md` — removed the "Qidi Max 4" link block. `SSH-Guide.md` — reworded Max4-specific mentions to describe the `legacy_mks` vs `01.01.02+` firmware distinction instead of printer model, preserving the credentials/prompt context for Q2 01.01.02+ users without naming Max4. `Filament-Config.md` — dropped the Max4 clause from the intro line.

References Qidi-Q2-superuser main-repo docs-only session (Max4 removal)

---

## Wiki-RC1.15 — Menu preview updated for RC3.00 (firmware submenu collapse)

- `Q2-Install-Guide.md` — updated menu preview block to RC3.00 layout (version string, removed `FIRMWARE` section and item `11) 01.01.02+ / qidi firmware` — options 2 and 3 now auto-detect firmware layout and route internally, so there is no separate firmware submenu). Updated the "Firmware layout note" in Section 1 to match.
- `Home.md` — bumped WIKI_VERSION to Wiki-RC1.15
- Supersedes the two outstanding AOI-repo `HANDOFF.md` carry-forward items about the stale RC2.52 menu renumbering — this update captures the current (post-collapse) layout in one pass.

References Qidi-Q2-superuser AOI RC3.00

---

## Wiki-RC1.14 — Menu preview updated for RC2.62

- `Q2-Install-Guide.md` — updated menu preview block to RC2.62 layout (version string, removed Camera status line, added option 6 Uninstall Mainsail, renumbered 7–11); updated "option 8 — Health Check" reference to "option 9"
- `Home.md` — bumped WIKI_VERSION to Wiki-RC1.14

---

## Wiki-RC1.13 — Mainsail required for box controls

- `Q2-BunnyBox-HelixScreen.md` — added "Mainsail is required for box controls" section after the BunnyBox intro. Clarifies that Qidi's stock UI and Fluidd fork only recognize Qidi's own box software, so Mainsail is needed for box controls/detection in Fluidd and Qidi Studio when running BunnyBox.

References #74

---

## Wiki-RC1.12 — Q2 Resources page

- `Q2-Resources.md` created — CAD and media downloads (Google Drive primary, GitHub Release backup), file naming convention, attribution
- `_Sidebar.md` — added Q2 Resources after Q2 FAQ in Qidi Q2 section
- `Home.md` — added Q2 Resources to All Pages; bumped WIKI_VERSION to Wiki-RC1.12
- GitHub Release `resources-v1.0` created with CAD, Media, and Mainline Configs zip assets plus standalone Attribution.md and Readme.md

---

## Wiki-RC1.11 — AOI menu and feature updates (RC2.51–RC2.55)

- `Q2-Install-Guide.md` — updated menu preview to RC2.55 layout; replaced `F)` reference with `10)`; replaced Section 5 (removed Idle Fan addon, added Update Macros and idle shutdown note); fixed Section 6 Revert option number (4 → 5)
- `Q2-Troubleshooting.md` — updated HelixScreen black screen entry to reflect RC2.49 auto-restart in Health Check
- `Q2-FAQ.md` — added Update Macros (option 4) and aoi.ini FAQ entries
- `Home.md` — bumped WIKI_VERSION to Wiki-RC1.11

---

## Wiki-RC1.1.0 — Wiki audit from issue #48

- `Q2-Install-Guide.md` — removed `sudo reboot` step (replaced with `FIRMWARE_RESTART` only), removed `SCREWS_TILT_CALCULATE` as required after-install step, deleted Section 7 (Filament Drying)
- `SSH-Guide.md` — added Q2 01.01.02+ credentials row (unverified placeholder), replaced PuTTY with Tabby recommendation
- `Q2-BunnyBox-HelixScreen.md` — added tip forming links under Tool changes mid-print, fixed broken Spoolman link (removed `.md` extension)
- `Plugins.md` — added Linux-only note
- `Printables.md` — removed inline riser settings sentence and following `---` divider
- `Max4-Install-Guide.md` — added Tuba's wiki reference (TODO placeholder for URL)
- `Q2-Troubleshooting.md` — created; migrated all Q2 + shared troubleshooting content from `Troubleshooting.md`; expanded MMU calibration and HelixScreen black screen entries
- `Max4-Troubleshooting.md` — created; migrated all Max4 + shared troubleshooting content from `Troubleshooting.md`
- `Troubleshooting.md` — deleted (replaced by printer-specific pages above)
- `Q2-JustFaster.md` — created; covers adaptive bed leveling, screw tilt calibration, box heater shutoff
- `Q2-FAQ.md` — removed 3 troubleshooting entries (moved to Q2-Troubleshooting.md); added SCREWS_TILT_CALCULATE FAQ entry
- `_Sidebar.md` — added Q2-JustFaster and Q2-Troubleshooting under Q2; added Max4-Troubleshooting under Max4; removed Troubleshooting entry; replaced **Claude** section with `[History](_claude/HANDOFF)`
- `Home.md` — updated nav link for troubleshooting; added new pages to All Pages; replaced Troubleshooting in Reference with Q2 + Max4 variants; bumped WIKI_VERSION to Wiki-RC1.1.0

---

## Wiki-RC1.05 — Sidebar control, Plugins nav page, Claude-doc hardening

- Created `_Sidebar.md` — explicit sidebar with controlled nav order; suppresses `_claude/` files from the auto-generated sidebar
- Created `Plugins.md` — nav-only consolidated plugins page; existing `Plugins-*.md` files unchanged
- Updated `Home.md` All Pages section — matches new sidebar groupings and order; SSH Guide listed under both Q2 and Max 4; Plugins.md added as top-level entry; Filament Config moved into Q2 section
- Corrected W001 in `_claude/LESSONS.md` — GitHub Wiki does index subdirectory `.md` files into sidebar; `_Sidebar.md` is required to suppress them
- Added W005 to `_claude/LESSONS.md` — no session brief without explicit user permission
- Added brief-permission gate (step 5) to `_claude/commands/start.md`
- Added permission warning block to `_claude/session_brief.md`
- WIKI_VERSION bumped to Wiki-RC1.05

---

## Wiki-RC1.04 — Fan calibration script rewrite + Calibrations.md update

- Replaced `assets/fan_test.py` with full rewrite (`fan_test2.py`): interactive IP prompt, two-phase measurement (speed-up lag + kickstart sweep), Orca Slicer output
- Rewrote Fan Timing Calibration section in `Calibrations.md`: removed manual IP-edit step, corrected wrong `printer.cfg` instruction, added Requirements block, updated steps to match new two-phase flow
- WIKI_VERSION bumped to Wiki-RC1.04

---

## Wiki-RC1.03 — Fix wiki links + revert mistaken table removals

- Fixed `Home.md` — stripped `.md` extension from all internal links (`.md` links navigate to raw file view, not rendered wiki pages)
- Reverted `SSH-Guide.md`, `Q2-Install-Guide.md`, `Max4-FAQ.md` — data tables incorrectly removed in RC1.02; only `Home.md` navigation was in scope
- Corrected `_claude/LESSONS.md` W003 — `.md` links do NOT resolve to rendered pages; omit extension always
- WIKI_VERSION bumped to Wiki-RC1.03

---

## Wiki-RC1.02 — Add `_claude/` folder + restructure Home.md All Pages table

- Branch: n/a — wiki repo pushes directly to `master`
- Created `_claude/session_brief.md` — wiki-adapted session brief template
- Created `_claude/HANDOFF.md` — this file; seeded with RC1.01 and RC1.0 history
- Created `_claude/LESSONS.md` — four seed entries W001–W004
- Created `_claude/commands/start.md` — wiki-scoped `/start` slash command
- Updated `Home.md` — flat All Pages table replaced with 6 grouped sections; WIKI_VERSION bumped to Wiki-RC1.02

---

## Wiki-RC1.01 — Move wiki to GitHub Wiki tab

- Branch: `claude/wiki-rc1-push`
- Wiki content pushed to `Qidi-Q2-superuser.wiki.git` (GitHub Wiki tab)
- `wiki/` folder removed from main repo
- README links updated to point to `github.com/.../wiki/` URLs
- WIKI_VERSION bumped to Wiki-RC1.01 in Home.md

---

## Wiki-RC1.0 — Wiki creation & repo restructure

- Branch: `claude/kind-albattani-0lgk38`
- Wiki created — 17 pages under `wiki/` plus `wiki/assets/` (docker-compose-spoolman.yml, docker-compose-octoapp.yml, fan_test.py)
- README rewritten — clean landing page, Thanks.md content absorbed, links point to wiki
- `All_in_One_Installer/` renamed to `docs/` — stale git clone Usage section updated to curl one-liners, CLAUDE.md stub deleted, Instructions.md links updated to wiki
- `Configurations/` dissolved — `Basic Changes/` deleted, `filament configs.txt` moved to `Q2/`, `My Resources.md` → `wiki/References.md`, `Filamet Configurations.md` → `wiki/Filament-Config.md`
- `Plugins/` dissolved — docker-compose files extracted to `wiki/assets/`, tutorial docs deleted, OctoEverywhere docker-compose deleted (no longer referenced)
- Deleted: `Beginers/`, `Q2/Instructions.md`, `Q2/FAQ-BunnyBox&Helixscreen.md`, `Max4/Instructions.md`, `Max4/FAQ.md`, `Calibrations/`, `Printables/`, `Thanks.md`
- No AIO_VERSION bump — docs and structure only
