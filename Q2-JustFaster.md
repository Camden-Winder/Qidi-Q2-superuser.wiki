# Q2 Just Faster

Day-to-day usage tips for **Just Faster Printer** (option 2) and **Just Faster Box** (option 3) installs.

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
