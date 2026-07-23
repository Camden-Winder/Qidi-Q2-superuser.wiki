# Q2 FAQ

---

## What does Health Check (option 9) actually check?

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

---

## What does "disable unnecessary processes" do?

Every install path (BunnyBox, Just Faster Printer, Just Faster Box) ends with an optional prompt: **"Would you like to disable unnecessary processes? (recommended)"**. Answering yes disables and masks background services that aren't needed for normal printing:

- `algo_app`, `QIDILink-client` — Qidi app / AI-detection services
- `bluetoothd`, `pulseaudio` — Bluetooth and audio, unused on a headless printer
- `lightdm` — display manager (not needed for Klipper's display stack)
- `xl2tpd`, `strongswan`, `openvpn` — VPN services
- `triggerhappy` — hotkey daemon (the printer has no physical buttons for it to watch)
- `packagekit` — background package-manager polling

It does **not** touch `QD_Q2` (touchscreen) or `polkitd` (required by Moonraker) — both stay running.

On **01.01.02+ firmware**, answering yes also applies a fix for animated loading-spinner GIFs in the stock touchscreen UI, which otherwise decode continuously in the background and use 50%+ of a CPU core even when idle. This only affects the spinner animation. See [Making qidiclient suck less](https://github.com/thelegendtubaguy/QidiMax4CommunityWiki/blob/main/docs/mods/making_qidiclient_suck_less.md) for the technical writeup.

Answering no skips both changes. You can re-run any install path later to be asked again.
