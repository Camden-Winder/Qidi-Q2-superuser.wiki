#!/usr/bin/env python3

# ============================================================================
# Qidi Q2 Fan Calibration Script — Orca Slicer Output
# ============================================================================
#
# Measures two Orca Slicer fan parameters:
#
#   kick_start_time
#       Emit max fan speed for this many seconds before dropping to the
#       target PWM. Helps fans that stall at low PWM from a dead stop.
#       Measured here by sweeping kickstart durations and picking the one
#       with the best first-spin / t90 / settle composite score.
#
#   fan_speedup_time
#       Start the fan this many seconds earlier than its scheduled start
#       so it reaches target speed on time. Measured here with a cold-start
#       run at target PWM (no kickstart) — the lag from command to 50 % of
#       stable RPM is the natural delay Orca needs to compensate for.
#
# Requirements:
#   - Moonraker must be reachable at BASE (host:7125)
#   - Fan must report RPM via fan_generic object (tachometer wire present)
#
# Usage:
#   1. Run:  python3 fan_calibration.py
#   2. Enter your printer's IP address when prompted.
#   3. Copy the "Orca Slicer Settings" block at the end into your profile.
# ============================================================================

import json
import statistics
import time
import urllib.parse
import urllib.request


# ============================================================================
# Configuration
# ============================================================================

# BASE is set at runtime by prompting the user for their printer's IP address.
# Port 7125 is Moonraker's default and rarely needs to change.
BASE = None  # assigned in prompt_config() before any network calls

# Must match the [fan_generic <name>] section in your Klipper config
FAN_NAME = "cooling_fan"

# Fan PWM percentages to test. 20 % and 40 % cover the low-speed stall range
# where kickstart matters most; add higher values if needed.
TARGETS = [20, 40]

# Kickstart durations (seconds) to sweep. Coarse steps are fine here —
# fan response is not sensitive enough to warrant finer resolution.
KICK_SWEEP = [0.0, 0.3, 0.5, 0.8, 1.0, 1.5, 2.0]

# Number of back-to-back trials per (target, kickstart) combination.
# Two trials catches outliers without inflating total run time too much.
TRIALS = 2


# ============================================================================
# Sampling / stability constants — generally safe to leave as-is
# ============================================================================

# Seconds between RPM polls. Moonraker updates ~25 Hz, so 40 ms matches well.
SAMPLE_DT = 0.04

# RPM readings below this threshold are treated as "fan not spinning" noise.
RPM_NOISE_FLOOR = 50

# Number of samples to include in the rolling-average smoothing window.
ROLLING_WINDOW = 5

# Width of the time window (seconds) used for stability detection.
STABILITY_WINDOW = 0.5

# Max peak-to-mean variation ratio allowed before RPM is considered stable.
STABILITY_PERCENT = 0.02

# Minimum seconds to wait before checking for stability (lets transients pass).
INITIAL_POST_TIME = 4.0

# Hard timeout per trial — declares stability timeout if RPM never settles.
MAX_POST_TIME = 10.0

# Fraction of stable RPM used as the speed-up threshold.
# 0.50 = "half speed" — a reasonable proxy for when the fan is meaningfully
# spinning and producing airflow. Orca needs to pre-start this many seconds
# early so the fan reaches this point by the time printing begins.
SPEEDUP_THRESHOLD = 0.50

# Seconds to wait between trials to let the fan fully spin down.
SETTLE_BETWEEN = 3.0

# HTTP retry / timeout settings for Moonraker requests.
HTTP_RETRIES = 5
HTTP_TIMEOUT = 10


# ============================================================================
# Moonraker helpers
# ============================================================================

def send_gcode(command, critical=False):
    """
    Send a G-code command to the printer via Moonraker's /printer/gcode/script
    endpoint.

    Args:
        command:  G-code string to send (e.g. "SET_FAN_SPEED FAN=x SPEED=1.0")
        critical: If True, re-raise the last exception after all retries fail.
                  If False, log a warning and return False instead.

    Returns:
        True on success, False if all retries failed (and critical=False).
    """

    url = (
        f"http://{BASE}/printer/gcode/script?"
        f"script={urllib.parse.quote(command)}"
    )

    last_error = None

    for attempt in range(HTTP_RETRIES):

        try:
            urllib.request.urlopen(url, timeout=HTTP_TIMEOUT).read()
            return True

        except Exception as e:
            last_error = e
            progress_print(
                f"[WARN] G-code send failed "
                f"(attempt {attempt + 1}/{HTTP_RETRIES}): {command}"
            )
            time.sleep(0.5)

    progress_print(f"[ERROR] Giving up on command: {command}")
    progress_print(f"[ERROR] Last error: {last_error}")

    if critical:
        raise last_error

    return False


def get_rpm():
    """
    Query the fan's current RPM from Moonraker's object status endpoint.

    Logs a warning once if repeated retries fail, so the user knows
    immediately if the fan name is wrong or the tachometer wire is missing,
    rather than waiting silently for a trial timeout.

    Returns:
        float RPM on success, or None if all retries failed.
    """

    url = (
        f"http://{BASE}/printer/objects/query?"
        f"fan_generic%20{FAN_NAME}"
    )

    for attempt in range(HTTP_RETRIES):

        try:
            data = json.loads(
                urllib.request.urlopen(url, timeout=HTTP_TIMEOUT).read()
            )
            return data["result"]["status"][f"fan_generic {FAN_NAME}"]["rpm"]

        except Exception as e:
            if attempt == HTTP_RETRIES - 1:
                # Only log on the final failure to avoid spamming during
                # transient network hiccups
                progress_print(
                    f"[WARN] get_rpm failed after {HTTP_RETRIES} attempts: {e}"
                )
                progress_print(
                    f"[WARN] Check FAN_NAME='{FAN_NAME}' matches your Klipper "
                    f"config and that the fan has a tachometer wire."
                )
            time.sleep(0.2)

    return None


def fan_off_and_wait(settle=None):
    """
    Stop the fan and wait for it to spin down completely before the next trial.

    Flushes multiple stale RPM readings to drain any values queued by
    Moonraker before the fan actually stopped.

    Args:
        settle: Seconds to wait for spin-down. Defaults to SETTLE_BETWEEN.
    """

    if settle is None:
        settle = SETTLE_BETWEEN

    send_gcode(f"SET_FAN_SPEED FAN={FAN_NAME} SPEED=0")
    time.sleep(settle)

    # Flush several stale readings — Moonraker may have multiple queued
    # values that still reflect the previous speed
    for _ in range(3):
        get_rpm()
        time.sleep(0.05)


# ============================================================================
# Progress bar
# ============================================================================

# Tracks whether the progress bar line is currently "open" (i.e. the cursor
# is sitting at the end of a \r line that hasn't been terminated yet).
# Used by progress_print() to insert a clean newline before any warn/error
# messages so they don't overwrite the bar mid-line.
_bar_line_open = False


def progress_print(message):
    """
    Print a message without corrupting an in-progress progress bar.

    If the bar is currently on the current line (cursor at end of \\r line),
    this first drops to a new line before printing the message, then leaves
    the bar state as closed so the next bar update redraws from scratch.

    Args:
        message: String to print.
    """

    global _bar_line_open

    if _bar_line_open:
        print()  # terminate the open \r line cleanly
        _bar_line_open = False

    print(message)


def print_progress_bar(completed, total, label="", bar_width=40):
    """
    Print a single-line dashed progress bar that overwrites itself in place.

    Displays:   [- - - - - -               ]  7/28  label

    The filled region alternates "- " pairs to create the dashed appearance.
    When completed >= total, the bar is finalized with a newline and the
    label is replaced with "done" so the completed state remains visible.

    Args:
        completed: Number of trials finished so far.
        total:     Total number of trials in this phase.
        label:     Description shown to the right of the counter while
                   running (e.g. "20% / kick=0.50s / trial 2"). Ignored
                   on the final completed update.
        bar_width: Width of the filled+empty bar region in characters.
    """

    global _bar_line_open

    filled = int(bar_width * completed / total) if total > 0 else 0
    empty  = bar_width - filled

    # Build filled region as repeating "- " pairs, trimmed to exact width
    fill_str = ("- " * ((filled // 2) + 1))[:filled]
    bar      = fill_str + " " * empty
    counter  = f"{completed}/{total}"

    done          = completed >= total
    display_label = "done" if done else label

    # \r returns to the start of the line; end="" suppresses the newline so
    # the next update overwrites this one
    print(f"\r  [{bar}]  {counter:>6}  {display_label}", end="", flush=True)

    if done:
        print()  # finalize with a real newline
        _bar_line_open = False
    else:
        _bar_line_open = True


# ============================================================================
# Core measurement routine
# ============================================================================

def measure_run(kick_s, target_pct):
    """
    Run a single fan trial and return timing metrics.

    Sequence:
        1. Apply kick_s seconds of full-speed kickstart (if kick_s > 0).
           Note: kickstart time is not included in any timing measurements —
           the clock starts only when the fan drops to target speed.
        2. Drop to target_pct PWM and start the clock.
        3. Poll RPM until stable or MAX_POST_TIME elapses.
        4. Compute stable RPM from the final STABILITY_WINDOW of samples.
        5. Derive first_nonzero, t90, t50, and settle_time from smoothed data.

    Kickstart duration intentionally does not affect the timing scores.
    The scoring rewards post-kickstart response quality only; the length of
    the kickstart itself is the variable being optimized.

    Args:
        kick_s:     Kickstart duration in seconds (0 = no kickstart).
        target_pct: Target fan speed as an integer percentage (e.g. 20 for 20%).

    Returns:
        Tuple of (stable_rpm, t90, first_nonzero, t50, settle_time) where:
            stable_rpm    — mean RPM in the final stable window
            t90           — seconds from target command to 90 % of stable RPM
            first_nonzero — seconds from target command to first RPM > noise floor
            t50           — seconds from target command to 50 % of stable RPM
                            (used as the speed-up time proxy)
            settle_time   — total elapsed seconds when sampling ended

        Any timing value may be None if the threshold was never crossed.
        Returns all-None tuple if no samples were collected.
    """

    target = target_pct / 100.0

    # --- Kickstart phase -------------------------------------------------------
    # Briefly run at full speed to overcome static friction and inertia.
    # Timing starts only after we drop to the actual target speed so that
    # kickstart duration does not inflate any of the lag measurements.
    if kick_s > 0:
        send_gcode(f"SET_FAN_SPEED FAN={FAN_NAME} SPEED=1.0")
        time.sleep(kick_s)

    # --- Target speed phase ----------------------------------------------------
    start_time = time.perf_counter()
    send_gcode(f"SET_FAN_SPEED FAN={FAN_NAME} SPEED={target:.4f}")

    samples = []  # list of (elapsed_seconds, rpm)

    while True:

        elapsed = time.perf_counter() - start_time
        rpm = get_rpm()

        if rpm is not None:
            samples.append((elapsed, rpm))

        # Don't check stability until the fan has had time to react
        if elapsed >= INITIAL_POST_TIME and is_stable(samples):
            break

        if elapsed >= MAX_POST_TIME:
            progress_print("[WARN] Stability timeout — RPM may not have settled")
            break

        time.sleep(SAMPLE_DT)

    # --- Guard: no data collected -----------------------------------------------
    if not samples:
        return (0, None, None, None, None)

    # --- Post-processing --------------------------------------------------------
    times = [t for t, _ in samples]
    rpms  = [r for _, r in samples]

    # Smooth RPM to reduce sensor noise before computing thresholds
    smooth = rolling_average(rpms, ROLLING_WINDOW)

    # Stable RPM = mean of smoothed values within the last STABILITY_WINDOW s
    stable_region = [
        rpm for t, rpm in zip(times, smooth)
        if times[-1] - t <= STABILITY_WINDOW
    ]
    stable_rpm = (
        statistics.mean(stable_region) if stable_region else smooth[-1]
    )

    # Time to first reading above the noise floor (fan just started moving)
    first_nonzero = next(
        (t for t, rpm in zip(times, smooth) if rpm > RPM_NOISE_FLOOR),
        None,
    )

    # Time to 50 % of stable RPM — proxy for Orca's fan_speedup_time.
    # This is the lag Orca needs to compensate for by starting the fan early.
    rpm_50 = stable_rpm * SPEEDUP_THRESHOLD
    t50 = next(
        (t for t, rpm in zip(times, smooth) if rpm >= rpm_50),
        None,
    )

    # Time to 90 % of stable RPM — used in kickstart scoring
    rpm_90 = stable_rpm * 0.90
    t90 = next(
        (t for t, rpm in zip(times, smooth) if rpm >= rpm_90),
        None,
    )

    settle_time = times[-1]

    return (stable_rpm, t90, first_nonzero, t50, settle_time)


# ============================================================================
# RPM processing helpers
# ============================================================================

def rolling_average(values, window):
    """
    Compute a causal rolling average over a list of values.

    Each output element is the mean of up to `window` preceding values
    (including the current one). No future samples are used, so this is
    safe for real-time-style data.

    Args:
        values: List of numeric RPM samples.
        window: Maximum number of samples to include in each average.

    Returns:
        List of smoothed values, same length as input.
    """

    output = []

    for i in range(len(values)):
        start = max(0, i - window + 1)
        subset = values[start:i + 1]
        output.append(sum(subset) / len(subset))

    return output


def is_stable(samples):
    """
    Return True when RPM has settled to a steady state.

    Looks at all samples within the last STABILITY_WINDOW seconds and
    checks whether their peak-to-mean ratio is below STABILITY_PERCENT.
    Requires at least 3 recent samples and a non-zero mean to avoid false
    positives during the initial spin-up or while the fan is still coasting
    down from a kickstart pulse.

    Args:
        samples: List of (elapsed_time, rpm) tuples in chronological order.

    Returns:
        True if RPM is stable, False otherwise.
    """

    if len(samples) < 5:
        return False

    latest_time = samples[-1][0]

    recent = [
        rpm for t, rpm in samples
        if latest_time - t <= STABILITY_WINDOW
    ]

    if len(recent) < 3:
        return False

    avg = statistics.mean(recent)

    if avg <= 0:
        return False

    variation = max(recent) - min(recent)

    return (variation / avg) < STABILITY_PERCENT


# ============================================================================
# Phase 1 — Speed-up time measurement (cold start, no kickstart)
# ============================================================================

def measure_speedup_times():
    """
    Measure the natural fan lag at each target PWM with no kickstart applied.

    This is the data source for Orca's fan_speedup_time setting. The fan is
    started cold at each target percentage and the time to reach
    SPEEDUP_THRESHOLD (default 50 %) of stable RPM is recorded. All trials
    are averaged per target to reduce noise.

    Returns:
        Dict mapping target_pct (int) -> mean t50 in seconds (or None if
        the threshold was never reached in any trial).
    """

    print("=" * 72)
    print("Phase 1: Speed-up time measurement (no kickstart)")
    print(
        f"  Measures lag from SET_FAN_SPEED to "
        f"{int(SPEEDUP_THRESHOLD * 100)}% of stable RPM."
    )
    print(
        "  This sets fan_speedup_time — how early Orca pre-starts the fan."
    )
    print("=" * 72)
    print()

    speedup_results = {}  # target_pct -> list of t50 values

    # Total trials across all targets for the progress bar
    phase1_total     = len(TARGETS) * TRIALS
    phase1_completed = 0

    print_progress_bar(0, phase1_total, "starting...")
    print()
    print(
        f"{'target':>6}  {'trial':>5}  "
        f"{'stable_rpm':>10}  {'t50 (speedup)':>13}"
    )

    for target_pct in TARGETS:

        speedup_results[target_pct] = []

        for trial in range(1, TRIALS + 1):

            print_progress_bar(
                phase1_completed,
                phase1_total,
                f"{target_pct}% / trial {trial}",
            )

            fan_off_and_wait()

            (
                stable_rpm,
                t90,
                first_nonzero,
                t50,
                settle_time,
            ) = measure_run(kick_s=0.0, target_pct=target_pct)

            phase1_completed += 1

            t50_str = (
                f"{t50 * 1000:.0f} ms" if t50 is not None else "n/a"
            )

            print_progress_bar(phase1_completed, phase1_total)
            print(
                f"        {target_pct:>5}%  {trial:>5}  "
                f"{stable_rpm:>10.0f}  {t50_str:>13}"
            )

            if t50 is not None:
                speedup_results[target_pct].append(t50)

    print()

    # Average t50 across all trials per target
    speedup_by_target = {}

    for target_pct, t50_values in speedup_results.items():

        if t50_values:
            mean_t50 = statistics.mean(t50_values)
            speedup_by_target[target_pct] = mean_t50
            print(
                f"  Target {target_pct}%: "
                f"mean speed-up lag = {mean_t50 * 1000:.0f} ms "
                f"({mean_t50:.2f} s)"
            )
        else:
            speedup_by_target[target_pct] = None
            print(f"  Target {target_pct}%: no valid t50 readings")

    print()

    return speedup_by_target


# ============================================================================
# Phase 2 — Kick-start time sweep
# ============================================================================

def sweep_kickstart():
    """
    Sweep kickstart durations at each target PWM and record timing metrics.

    Both trials per combination are stored. Scoring and best-pick happen
    separately in pick_best_kickstart(), which averages across trials before
    comparing kick durations.

    Returns:
        Dict mapping (target_pct, kick_s) -> list of result dicts, each with
        keys: stable_rpm, first_nonzero, t90, t50, settle_time.
    """

    print("=" * 72)
    print("Phase 2: Kick-start sweep")
    print(
        "  Finds the shortest kickstart that reliably spins the fan up."
    )
    print(
        "  This sets kick_start_time in Orca."
    )
    print("=" * 72)
    print()

    # results[(target_pct, kick_s)] = list of per-trial metric dicts
    results = {}

    phase2_total     = len(TARGETS) * len(KICK_SWEEP) * TRIALS
    phase2_completed = 0

    print_progress_bar(0, phase2_total, "starting...")
    print()
    print(
        f"{'target':>6}  {'kick_s':>6}  {'trial':>5}  "
        f"{'stable':>7}  {'first_nz':>9}  {'t90':>7}  {'settle':>8}"
    )

    for target_pct in TARGETS:

        for kick_s in KICK_SWEEP:

            key = (target_pct, kick_s)
            results[key] = []

            for trial in range(1, TRIALS + 1):

                print_progress_bar(
                    phase2_completed,
                    phase2_total,
                    f"{target_pct}% / kick={kick_s:.2f}s / trial {trial}",
                )

                fan_off_and_wait()

                try:
                    (
                        stable_rpm,
                        t90,
                        first_nonzero,
                        t50,
                        settle_time,
                    ) = measure_run(kick_s, target_pct)

                except Exception as e:
                    phase2_completed += 1
                    print_progress_bar(phase2_completed, phase2_total)
                    progress_print(
                        f"        [ERROR] Trial failed: "
                        f"{target_pct}% kick={kick_s:.2f}s — {e}"
                    )
                    continue

                phase2_completed += 1

                results[key].append({
                    "stable_rpm"    : stable_rpm,
                    "first_nonzero" : first_nonzero,
                    "t90"           : t90,
                    "t50"           : t50,
                    "settle_time"   : settle_time,
                })

                fnz_str = (
                    f"{first_nonzero * 1000:.0f}ms"
                    if first_nonzero is not None else "n/a"
                )
                t90_str = (
                    f"{t90 * 1000:.0f}ms"
                    if t90 is not None else "n/a"
                )
                settle_str = (
                    f"{settle_time * 1000:.0f}ms"
                    if settle_time is not None else "n/a"
                )

                print_progress_bar(phase2_completed, phase2_total)
                print(
                    f"        {target_pct:>5}%  {kick_s:>6.2f}  {trial:>5}  "
                    f"{stable_rpm:>7.0f}  {fnz_str:>9}  "
                    f"{t90_str:>7}  {settle_str:>8}"
                )

        print()

    return results


# ============================================================================
# Scoring — pick best kickstart per target
# ============================================================================

def pick_best_kickstart(results):
    """
    Select the best kickstart duration for each target PWM.

    Trials are averaged per (target, kick_s) combination before scoring,
    so a kickstart that performed well once but poorly once is not
    unfairly favoured over a consistently good one.

    Scoring formula (lower is better):
        score = 0.4 * mean_first_nonzero + 0.4 * mean_t90 + 0.2 * mean_settle

    Combinations where any trial produced a None timing are excluded, as
    this indicates the fan failed to start or reach the threshold reliably.
    Ties are broken by choosing the shorter kickstart duration.

    Args:
        results: Dict from sweep_kickstart():
                 {(target_pct, kick_s): [per-trial metric dicts]}

    Returns:
        Dict mapping target_pct (int) -> best kick_s (float).
        Empty dict if no valid results exist for any target.
    """

    best_kick_by_target = {}

    for target_pct in TARGETS:

        scored = []

        for kick_s in KICK_SWEEP:

            key        = (target_pct, kick_s)
            trial_list = results.get(key, [])

            if not trial_list:
                continue

            # Exclude this kick_s if any trial produced a None timing —
            # unreliable starts should not be selected
            if any(
                None in (r["first_nonzero"], r["t90"], r["settle_time"])
                for r in trial_list
            ):
                continue

            mean_first_nonzero = statistics.mean(
                r["first_nonzero"] for r in trial_list
            )
            mean_t90 = statistics.mean(
                r["t90"] for r in trial_list
            )
            mean_settle = statistics.mean(
                r["settle_time"] for r in trial_list
            )

            score = (
                mean_first_nonzero * 0.4
                + mean_t90         * 0.4
                + mean_settle      * 0.2
            )

            scored.append((score, kick_s))

        if not scored:
            continue

        # Lowest score wins; break ties by choosing the shorter kickstart
        _, best_kick = min(scored, key=lambda x: (x[0], x[1]))
        best_kick_by_target[target_pct] = best_kick

    return best_kick_by_target


# ============================================================================
# Startup helpers
# ============================================================================

def prompt_config():
    """
    Interactively prompt the user for their printer's IP address at startup,
    eliminating the need to manually edit the script before running.

    Accepts bare IPs ("192.168.1.100"), hostnames ("qidi.local"), or full
    host:port strings ("192.168.1.100:7125"). If no port suffix is present
    (detected as no colon after the last bracket for IPv6 safety), Moonraker's
    default port 7125 is appended automatically.

    IPv6 note: bare IPv6 addresses like "fe80::1" contain colons but have no
    port; wrap them as "[fe80::1]" to get "[fe80::1]:7125" appended, or supply
    the full "[fe80::1]:7125" directly.

    Sets the global BASE variable used by all Moonraker helpers.
    """

    global BASE

    print()
    print("=" * 72)
    print("Qidi Q2 Fan Calibration — Orca Slicer Output")
    print("=" * 72)
    print()
    print("Enter your printer's IP address or hostname.")
    print("Examples:  192.168.1.100   |   qidi.local   |   192.168.1.100:7125")
    print()

    while True:

        raw = input("Printer IP / hostname: ").strip()

        if not raw:
            print("[ERROR] No address entered. Please try again.")
            continue

        # Port detection: check whether the string ends with ]:port (bracketed
        # IPv6) or host:port (IPv4 / hostname). A bare IPv6 like "fe80::1"
        # has colons but no port suffix — we append 7125 in that case too.
        has_port = (
            raw.startswith("[") and "]:" in raw   # bracketed IPv6 with port
        ) or (
            ":" in raw
            and not raw.startswith("[")        # not a bare IPv6 bracket
            and raw.count(":") == 1            # exactly one colon = host:port
        )

        BASE = raw if has_port else f"{raw}:7125"

        print(f"\n  Connecting to {BASE} ...", end=" ", flush=True)

        try:
            test_url = f"http://{BASE}/printer/info"
            urllib.request.urlopen(test_url, timeout=HTTP_TIMEOUT).read()
            print("OK")
            break

        except Exception as e:
            print(f"FAILED\n  {e}")
            print("  Check the address and make sure Moonraker is running.\n")


def check_printer_idle():
    """
    Query Moonraker's print_stats object and abort if a print job is active.

    Endpoint: /printer/objects/query?print_stats
    Response path: result.status.print_stats.state

    Known states:
        'standby'  — no job loaded, safe to run calibration
        'complete' — last job finished, safe to run calibration
        'printing' — actively printing, must not interfere
        'paused'   — print is paused but job is still loaded, must not interfere
        'error'    — job ended in an error state

    Only 'standby' and 'complete' are considered safe. Any other state
    causes the script to print a clear message and exit without sending
    any commands to the printer.
    """

    print("  Checking printer state ...", end=" ", flush=True)

    try:
        url  = f"http://{BASE}/printer/objects/query?print_stats"
        data = json.loads(
            urllib.request.urlopen(url, timeout=HTTP_TIMEOUT).read()
        )
        state = (
            data
            .get("result", {})
            .get("status", {})
            .get("print_stats", {})
            .get("state", "unknown")
        )

    except Exception as e:
        print(f"FAILED\n  Could not read print_stats: {e}")
        print("  Aborting to avoid interfering with an unknown printer state.")
        raise SystemExit(1)

    if state in ("standby", "complete"):
        print(f"OK ({state})")
        return

    reasons = {
        "printing" : "A print is currently in progress.",
        "paused"   : "A print is paused. Resume or cancel it first.",
        "error"    : "The printer is in an error state. Clear it first.",
    }

    reason = reasons.get(state, f"Unexpected print_stats state: '{state}'.")

    print(f"UNSAFE ({state})")
    print()
    print(f"  [ABORT] {reason}")
    print("  Calibration cancelled — no commands were sent to the printer.")

    raise SystemExit(1)


# ============================================================================
# Main
# ============================================================================

def main():

    prompt_config()

    print()
    print(f"  Printer : {BASE}")
    print(f"  Fan     : {FAN_NAME}")
    print(f"  Targets : {TARGETS}")
    print()

    # Abort immediately if the printer is busy — never interfere with a print
    check_printer_idle()
    print()

    # ------------------------------------------------------------------
    # Phase 1: measure speed-up lag (cold start, no kickstart)
    # ------------------------------------------------------------------
    speedup_by_target = measure_speedup_times()

    # ------------------------------------------------------------------
    # Phase 2: sweep kickstart durations, score, pick best per target
    # ------------------------------------------------------------------
    kick_results = sweep_kickstart()

    # Stop the fan now that all trials are done
    fan_off_and_wait(settle=1.0)

    best_kick_by_target = pick_best_kickstart(kick_results)

    # ------------------------------------------------------------------
    # Derive final Orca values
    # ------------------------------------------------------------------

    # fan_speedup_time = worst-case (highest) lag across all targets.
    # Orca applies a single value globally, so we must cover the slowest
    # target (lowest PWM) to guarantee the fan is up to speed in all cases.
    valid_speedups = [
        v for v in speedup_by_target.values() if v is not None
    ]
    fan_speedup_time = max(valid_speedups) if valid_speedups else None

    # kick_start_time = worst-case kickstart across all targets.
    # Same reasoning: one global value must cover all PWM levels.
    valid_kicks = list(best_kick_by_target.values())
    kick_start_time = max(valid_kicks) if valid_kicks else None

    # ------------------------------------------------------------------
    # Results summary
    # ------------------------------------------------------------------

    print("=" * 72)
    print("Results Summary")
    print("=" * 72)
    print()

    print("Speed-up lag by target (Phase 1):")
    for target_pct in TARGETS:
        v = speedup_by_target.get(target_pct)
        v_str = f"{v:.2f} s ({v * 1000:.0f} ms)" if v is not None else "n/a"
        print(f"  {target_pct}%: {v_str}")
    print()

    print("Best kickstart by target (Phase 2):")
    for target_pct in TARGETS:
        k = best_kick_by_target.get(target_pct)
        k_str = f"{k:.2f} s" if k is not None else "n/a"
        print(f"  {target_pct}%: {k_str}")
    print()

    # ------------------------------------------------------------------
    # Orca Slicer settings output
    # ------------------------------------------------------------------

    print("=" * 72)
    print("Orca Slicer Settings")
    print("=" * 72)
    print()
    print("Copy these values into your filament or printer profile.")
    print("Location: Orca Slicer → Filament → Cooling → Fan settings")
    print()

    if kick_start_time is not None:
        print(
            f"  kick_start_time  = {kick_start_time:.2f}"
            f"   # seconds at max speed before dropping to target PWM"
        )
    else:
        print("  kick_start_time  = (could not be determined)")

    if fan_speedup_time is not None:
        print(
            f"  fan_speedup_time = {fan_speedup_time:.2f}"
            f"   # seconds early to start the fan before it is needed"
        )
    else:
        print("  fan_speedup_time = (could not be determined)")

    print()
    print("Done.")


if __name__ == "__main__":
    main()
