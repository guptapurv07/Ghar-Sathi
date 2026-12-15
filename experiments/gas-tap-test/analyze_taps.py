#!/usr/bin/env python3
"""Analyse phone recordings of taps on an LPG cylinder.

For every WAV file in a folder, the script finds each tap, measures its
main ringing frequency and how fast the ring dies away, then compares the
labels. A file's label is the part of its name before the first
underscore, so full_1.wav is "full" and low_3.wav is "low".

Usage:
    python analyze_taps.py recordings/
"""

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.io import wavfile
from scipy.signal import find_peaks

WINDOW_S = 0.25        # seconds of sound analysed after each tap
MIN_GAP_S = 0.4        # taps closer together than this count as one
FMIN, FMAX = 150, 8000  # frequency range (Hz) searched for the ring
DECAY_DB = 20          # decay time = time for the ring to fall by this many dB
GRID = np.arange(FMIN, FMAX + 1, 1.0)  # common 1 Hz grid for averaging spectra


def load_mono(path):
    """Read a WAV file as mono floats scaled to [-1, 1]."""
    rate, data = wavfile.read(path)
    data = data.astype(np.float64)
    if data.ndim > 1:
        data = data.mean(axis=1)
    peak = np.max(np.abs(data))
    if peak > 0:
        data /= peak
    return rate, data


def envelope(x, rate, ms=5):
    """Smoothed loudness of the signal (RMS over a short window)."""
    n = max(1, int(rate * ms / 1000))
    return np.sqrt(np.convolve(x ** 2, np.ones(n) / n, mode="same"))


def find_taps(x, rate):
    """Sample positions where taps start."""
    env = envelope(x, rate)
    threshold = max(0.2 * env.max(), 5 * np.median(env))
    peaks, _ = find_peaks(env, height=threshold, distance=int(MIN_GAP_S * rate))
    return [max(0, p - int(0.005 * rate)) for p in peaks]


def analyse_tap(x, rate, start):
    """Main frequency (Hz), decay time (s) and spectrum of one tap."""
    seg = x[start:start + int(WINDOW_S * rate)]
    if len(seg) < int(0.05 * rate):
        return None

    windowed = seg * np.hanning(len(seg))
    nfft = 1 << (int(np.ceil(np.log2(len(windowed)))) + 1)  # zero-pad for finer bins
    spectrum = np.abs(np.fft.rfft(windowed, nfft))
    freqs = np.fft.rfftfreq(nfft, 1 / rate)

    band = (freqs >= FMIN) & (freqs <= min(FMAX, rate / 2))
    if not band.any():
        return None
    peak_freq = freqs[band][np.argmax(spectrum[band])]

    env = envelope(seg, rate)
    top = int(np.argmax(env))
    env_db = 20 * np.log10(env[top:] / env[top] + 1e-12)
    below = np.nonzero(env_db < -DECAY_DB)[0]
    decay_s = below[0] / rate if below.size else float("nan")

    spec_on_grid = np.interp(GRID, freqs, spectrum / spectrum[band].max())
    return peak_freq, decay_s, spec_on_grid


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="folder with <label>_<n>.wav files")
    parser.add_argument("--out", type=Path, default=Path("."),
                        help="where to write results.csv and spectra.png")
    args = parser.parse_args()

    files = sorted(args.folder.glob("*.wav"))
    if not files:
        sys.exit(f"No .wav files found in {args.folder}")

    rows = []
    spectra = defaultdict(list)
    for path in files:
        label = path.stem.split("_")[0].lower()
        rate, x = load_mono(path)
        for i, start in enumerate(find_taps(x, rate), 1):
            result = analyse_tap(x, rate, start)
            if result is None:
                continue
            peak_freq, decay_s, spec = result
            rows.append({"file": path.name, "label": label, "tap": i,
                         "peak_hz": round(peak_freq, 1),
                         "decay_ms": round(decay_s * 1000, 1)})
            spectra[label].append(spec)

    if not rows:
        sys.exit("No taps found. Check that the recordings contain clear taps.")

    args.out.mkdir(parents=True, exist_ok=True)
    with open(args.out / "results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    print(f"{'label':<8}{'taps':>6}{'peak Hz (mean ± sd)':>24}{'decay ms (mean ± sd)':>24}")
    for label in sorted(spectra):
        sel = [r for r in rows if r["label"] == label]
        hz = np.array([r["peak_hz"] for r in sel])
        ms = np.array([r["decay_ms"] for r in sel])
        print(f"{label:<8}{len(sel):>6}"
              f"{np.mean(hz):>14.1f} ± {np.std(hz):<7.1f}"
              f"{np.nanmean(ms):>14.1f} ± {np.nanstd(ms):<7.1f}")

    fig, ax = plt.subplots(figsize=(10, 5))
    for label in sorted(spectra):
        mean = np.mean(spectra[label], axis=0)
        ax.plot(GRID, 20 * np.log10(mean / mean.max() + 1e-12),
                label=f"{label} ({len(spectra[label])} taps)")
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Level (dB, relative to the label's peak)")
    ax.set_title("Average tap spectrum by gas level")
    ax.set_ylim(-60, 2)
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(args.out / "spectra.png", dpi=150)

    print(f"\nWrote {args.out / 'results.csv'} and {args.out / 'spectra.png'}")


if __name__ == "__main__":
    main()
