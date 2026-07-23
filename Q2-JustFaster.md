# Q2 Just Faster

## What is done

- Faster `print_start` start (compatible with Bunny Box)
- Better `print_end`
    - Lowers the bed all the way down
    - Begins a timer for idle fan shutdowns that leaves the box on
- Disables unused processes so the system runs faster

Day-to-day usage tips for **Just Faster Printer** (option 2) and **Just Faster Box** (option 3) installs.

---

## After Install

The installer backs up your config and writes the optimised macro files. After it finishes:

1. If prompted **"Would you like to disable unnecessary processes? (recommended)"**, answering yes is safe for normal Q2 use. See [Q2 FAQ](Q2-FAQ) for exactly what it disables.
2. On **01.01.02+ firmware**, saying yes to that prompt also applies a fix for the stock touchscreen's animated loading spinners, which otherwise run continuously in the background even when idle. This only stops the spinner animation — nothing else about the stock UI changes.
3. Run `FIRMWARE_RESTART` from the Fluidd console or touchscreen.

The stock touchscreen UI is unchanged for both Just Faster Printer and Just Faster Box.

---

## Adaptive bed leveling

Both JFP and JFB install KAMP and set up adaptive bed leveling by default.

- **`G31`** — enables adaptive bed leveling (default state after install). Every `PRINT_START` runs a KAMP adaptive mesh over the actual print area.
- **`G32`** — disables adaptive bed leveling. `PRINT_START` loads the existing `default` mesh profile instead of running a new mesh. Useful for fast test prints or debugging.

To re-enable after disabling: run `G31` once from the Fluidd console or touchscreen. The setting takes effect immediately for the next print — no restart needed.

KAMP saves the adaptive mesh to the `kamp` profile. Your manually-saved `default` mesh is not overwritten by print-start meshing.

---

## Screw tilt calibration

`SCREWS_TILT_CALCULATE` (or the `Screw_Tilt_adjust` macro button in Fluidd) helps level the bed mechanically by measuring how much each corner screw needs to turn.

- Not required after every print — run it once after first setup or after moving the printer
- Follow the on-screen instructions to adjust each corner screw until all readings are within tolerance
- Video guide: [YouTube — Screw Tilt Calibration](https://www.youtube.com/watch?v=APAbl5PGEh0)

---

## Box heater at end of print (Just Faster Box only)

By default, the Qidi Box heater keeps running after a print ends. To shut it off automatically:

1. Open `gcode_macro-JustFasterBox.cfg` in your config editor (Fluidd → Configuration)
2. Find the `PRINT_END` macro
3. Uncomment the `DISABLE_BOX_HEATER` line:

```
# DISABLE_BOX_HEATER  ← remove the # to enable auto shutoff
```

Save and run `FIRMWARE_RESTART`. The heater will now turn off at the end of every print.
