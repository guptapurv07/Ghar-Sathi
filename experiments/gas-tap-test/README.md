# Gas tap test

**Question:** can a phone hear the difference between a full, a half-full and a nearly empty LPG cylinder?

If the main ringing frequency or the decay time of a tap changes consistently with the gas level, the gas level check is feasible, and these recordings become our first training data.

## How to record

1. **Weigh the cylinder** on a bathroom scale and note the weight.
2. **Hold the phone about 10 cm from the cylinder body**, at the same spot every time, and start a voice recorder app. Save as WAV if the app allows. If it saves `.m4a`, convert it with `ffmpeg -i tap.m4a tap.wav`.
3. **Tap the side of the cylinder body with a steel spoon**, at the same height each time: 5 taps, about 1 second apart. Tap the body only, never the valve or the regulator.
4. **Name the file** `<label>_<number>.wav`, where the label is `full`, `half` or `low`. For example: `full_1.wav`, `half_2.wav`, `low_1.wav`.
5. **Put the file in `recordings/`** and add a line to `weights.csv` with the label and the weight.

Repeat as the cylinder empties over the following weeks, so each label has recordings from more than one day.

## How to run

```bash
pip install -r requirements.txt
python analyze_taps.py recordings/
```

The script finds every tap in every file and writes:

- `results.csv`: one row per tap, with its main frequency and decay time
- `spectra.png`: the average sound spectrum for each label, overlaid
- a summary table in the terminal

## What we look for

- **Clear, consistent differences between labels:** the phone can tell the levels apart, so we train a small classifier on these features.
- **Differences that overlap or change from day to day:** we fall back to predicting the run-out day from the family's usage, logged at each refill.
