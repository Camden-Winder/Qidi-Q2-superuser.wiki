# Max 4 Troubleshooting

---

## Klipper won't start after install

Run:

```bash
journalctl -u klipper -n 50 --no-pager
```

Look for `Option '...' is not valid in section '...'` or `Unable to open config file` errors. Then run **option 6 — Run all verifiers** from the Max 4 AIO menu; it detects and offers to fix the most common causes, including orphan includes, duplicate macro definitions, and invalid Klipper options.

---

## Stock screen doesn't come back after Revert to Backup

The Health Check runs automatically at the end of every revert. If the touchscreen doesn't come back up, re-run the AIO and choose **option 6 — Run all verifiers** to re-check and attempt to fix the display service state.

---

## `Cannot reach raw.githubusercontent.com`

This is a network or DNS issue from the printer — not a problem with the installer. The AIO requires outbound HTTPS to GitHub.

- Make sure the printer has internet access, not just local network
- Check your router's DNS settings
- Apply the DNS Fix from **option 3 — System Optimizations** in the Max 4 AIO — this removes the hardcoded Chinese DNS resolver that ships on the Max 4

---

## `Host key verification failed` on SSH

This happens when the printer was reflashed and its SSH key changed. Run:

```sh
ssh-keygen -R <printer-ip>
```

Then reconnect.

---

## No stock backup exists (`~/mudstockbackups/` empty or missing)

The backup is taken on the first AIO run. If your configs were already changed before the first run, the backup will include those changes — or the directory may not exist yet.

To get a clean baseline: restore from a Qidi factory image first, then run the AIO to capture a clean stock snapshot.

---

## `saved_variables.cfg` missing

Create it manually. SSH into the printer and run:

```bash
cat > /home/qidi/printer_data/config/saved_variables.cfg << 'EOF'
[Variables]
box_count = 4
enable_box = 0
z_offset = 0.0
EOF
```

Or see the full template in [Max 4 FAQ](Max4-FAQ#saved_variablescfg-missing).

---

## `box_count` not readable

Same cause as `saved_variables.cfg` missing — see above.

---

## I accidentally broke my config

Run the AIO and choose **Revert to Backup**. The `_FIRST_STOCK` snapshot contains your original factory config and is always preserved, even if you run the installer multiple times.
