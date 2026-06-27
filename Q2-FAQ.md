# Q2 FAQ

---

## What does Health Check (option 8) actually check?

The Health Check runs a suite of verifiers across your Klipper config:

- Orphan includes — `[include X]` lines whose target file doesn't exist
- Duplicate macro definitions — e.g. two `BED_MESH_CALIBRATE` definitions
- Invalid Klipper options — keys that don't belong in a section (e.g. `timeout:` inside `[bed_mesh]`)
- Leftover MMU artifacts — Happy Hare v3 `extras/mmu/` package or `mmu_*.py` symlinks that survive after a revert
- Display service state — checks that the correct screen service is running after a revert

It reports problems and offers to fix the most common ones automatically.

---

## Where are my backups stored?

The AIO creates timestamped backups in `~/mudstockbackups/` on the printer before every install and revert. The very first backup is labeled `_FIRST_STOCK` — this is what **Revert to Backup** restores from.

```bash
ls ~/mudstockbackups/
```

---

## Can I run the AIO more than once?

Yes. Most install paths are idempotent — running them again on an already-installed printer is safe and will re-apply any changes. The installer detects current state and adjusts accordingly.

---

## Do I need to run SCREWS_TILT_CALCULATE?

Not required after every print. It is worth running once after first setup or if you move the printer. See [Q2 Just Faster — Screw Tilt Calibration](Q2-JustFaster#screw-tilt-calibration) for a video walkthrough, or watch the [YouTube guide](https://www.youtube.com/watch?v=APAbl5PGEh0) directly.

---

## What does option 4 (Update Macros) do?

It re-fetches all AOI-owned macro files for your installed group — `gcode_macro.cfg`, `printer.cfg` (BunnyBox only), and all four KAMP files. It reads your install group from `aoi.ini` to know which macro set to pull.

You will be warned that any custom modifications to these files will be overwritten before it proceeds.

---

## What is `aoi.ini`?

`aoi.ini` is a small state file the AIO writes to `~/printer_data/config/aoi.ini` after a successful install. It records which install group you used, which AIO version installed it, and when. You can inspect it any time:

```bash
cat ~/printer_data/config/aoi.ini
```

Expected output after a BunnyBox install:
```ini
[aoi]
install_version=RC2.55
macro_version=RC2.55
install_group=BunnyBox
install_date=2026-06-27
```

This file replaces the old empty `.aio_installed` marker used in versions before RC2.52.
