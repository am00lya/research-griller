#!/usr/bin/env python3
"""Generate the synthetic data for examples/sleep-study.

MAINTAINERS ONLY. This file contains the ground truth for the example, which
is why it lives outside the example folder: during a mock defense the agent
reads examples/sleep-study/, and it should not find the answer there.

The study it imitates: about 40 participants are randomized to use a
blue-light-filter phone app in the evening for a week, or not (control). The
next morning each does a two-choice reaction-time task (32 trials) and fills in
a short questionnaire.

Ground truth, built into the generating process below:

* The app has NO effect on anything. Group membership is never used when
  reaction times or questionnaire answers are generated.
* Participants differ a lot from each other (a random intercept with an SD of
  about 55 ms), and trials within a participant are correlated (AR(1) noise
  plus a slow drift across the session). So the participant, not the trial,
  is the unit of analysis.
* Caffeine intake that morning speeds reaction time a little
  (CAFFEINE_EFFECT_MS_PER_MG). It is a real covariate, unrelated to group.
* A shared "how rested am I" trait links the questionnaire items to each other
  and weakly to reaction time.
* Realistic mess: a few lapse trials (1-2.5 s), a few no-response timeouts,
  some missing questionnaire values, and three participants with odd data:
  one "lapser" in each arm (many very slow trials) and one "anticipator" in
  the control arm (many implausibly fast, often wrong presses). Plus one
  data-entry slip in a questionnaire field.

Any "effect of the app" that an analysis of this data reports is therefore a
false positive. docs/example-answer-key.md explains which analysis choices
produce it.

Standard library only. Usage (from the project root):

    python3 tools/make_example_data.py            # writes the example CSVs
    python3 tools/make_example_data.py --seed 7 --out /some/dir
"""

import argparse
import csv
import math
import os
import random

# The seed was chosen (see docs/example-answer-key.md, "How the seed was
# picked") so that the flawed analysis in examples/sleep-study/analysis.py
# reports a significant reaction-time effect while a participant-level
# analysis does not. Changing the seed or ANY parameter below changes the
# random stream, so the data, the participant IDs hard-coded in analysis.py
# (EXCLUDED) and every number in results.txt and the answer key would need
# to be redone.
DEFAULT_SEED = 853

N_PARTICIPANTS = 40          # 20 per arm
N_TRIALS = 32

# Reaction time model (ms)
RT_GRAND_MEAN = 470.0
RT_BETWEEN_SD = 55.0         # participant random intercept
RT_WITHIN_SD = 55.0          # trial-level noise SD (before AR filtering)
RT_AR1 = 0.45                # autocorrelation of consecutive trials
RT_DRIFT_SD = 1.0            # per-participant slope across trials (ms/trial)
RT_EXGAUSS_TAU = 45.0        # right-skew tail
RT_FLOOR = 200.0
CAFFEINE_EFFECT_MS_PER_MG = -0.08
RESTED_EFFECT_MS = -12.0     # per SD of the latent "rested" trait

LAPSE_RATE = 0.02            # ordinary participants
LAPSER_LAPSE_RATE = 0.22     # the two odd "lapser" participants
TIMEOUT_RATE = 0.01          # no response within 2.5 s
ANTICIPATION_RATE = 0.30     # the odd "anticipator" participant
ERROR_RATE = 0.05

APP_EFFECT_MS = 0.0          # the truth: no effect

MISSING_QUESTIONNAIRE_RATE = 0.02    # per questionnaire cell


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def likert(rng, mean, sd, lo, hi):
    return int(clamp(round(rng.gauss(mean, sd)), lo, hi))


def generate(seed=DEFAULT_SEED):
    """Return (participants, trials) as lists of dicts."""
    rng = random.Random(seed)

    ids = ["P%02d" % i for i in range(1, N_PARTICIPANTS + 1)]
    groups = ["app"] * (N_PARTICIPANTS // 2) + ["control"] * (N_PARTICIPANTS - N_PARTICIPANTS // 2)
    rng.shuffle(groups)

    app_ids = [p for p, g in zip(ids, groups) if g == "app"]
    ctrl_ids = [p for p, g in zip(ids, groups) if g == "control"]
    lapsers = {rng.choice(app_ids), rng.choice(ctrl_ids)}
    anticipator = rng.choice([p for p in ctrl_ids if p not in lapsers])

    participants = []
    trials = []

    for pid, group in zip(ids, groups):
        age = rng.choice([18, 19, 19, 20, 20, 20, 21, 21, 22, 23, 24, 26])
        sex = rng.choice(["F", "M"]) if rng.random() < 0.97 else "other"
        caffeine = max(0, int(round(rng.choice([0, 0, 0, 1, 1, 1, 2, 2, 3]) * 90 + rng.gauss(0, 20))))
        caffeine = 0 if caffeine < 25 else caffeine
        rested = rng.gauss(0, 1)

        # Questionnaire: driven by the rested trait, never by group.
        sleep_hours = round(clamp(rng.gauss(7.0 + 0.5 * rested, 0.8), 4.0, 10.0) * 4) / 4
        sleep_quality = likert(rng, 6.0 + 1.0 * rested, 1.4, 1, 10)
        sleepiness_kss = likert(rng, 5.0 - 0.9 * rested, 1.3, 1, 9)
        mood = likert(rng, 6.5 + 0.6 * rested, 1.5, 1, 10)
        alertness = likert(rng, 5.5 + 0.8 * rested, 1.5, 1, 10)

        row = {
            "participant_id": pid,
            "group": group,
            "age": age,
            "sex": sex,
            "caffeine_mg": caffeine,
            "sleep_hours": sleep_hours,
            "sleep_quality": sleep_quality,
            "sleepiness_kss": sleepiness_kss,
            "mood": mood,
            "alertness_self": alertness,
        }
        for col in ("caffeine_mg", "sleep_hours", "sleep_quality", "sleepiness_kss", "mood", "alertness_self"):
            if rng.random() < MISSING_QUESTIONNAIRE_RATE:
                row[col] = ""
        participants.append(row)

        # Reaction times. Note: group is not an input here.
        mu = (RT_GRAND_MEAN + rng.gauss(0, RT_BETWEEN_SD)
              + CAFFEINE_EFFECT_MS_PER_MG * caffeine
              + RESTED_EFFECT_MS * rested
              + APP_EFFECT_MS * 0)
        slope = rng.gauss(0, RT_DRIFT_SD)
        lapse_rate = LAPSER_LAPSE_RATE if pid in lapsers else LAPSE_RATE
        e = 0.0
        for t in range(1, N_TRIALS + 1):
            e = RT_AR1 * e + math.sqrt(1 - RT_AR1 ** 2) * rng.gauss(0, RT_WITHIN_SD)
            rt = mu + slope * (t - N_TRIALS / 2) + e + rng.expovariate(1 / RT_EXGAUSS_TAU) - RT_EXGAUSS_TAU
            rt = max(RT_FLOOR, rt)
            correct = 0 if rng.random() < ERROR_RATE else 1
            u = rng.random()
            if pid == anticipator and u < ANTICIPATION_RATE:
                rt = rng.uniform(90, 170)
                correct = 1 if rng.random() < 0.5 else 0
            elif u < lapse_rate:
                rt = rng.uniform(1000, 2500)
            elif rng.random() < TIMEOUT_RATE:
                rt = None
                correct = 0
            trials.append({
                "participant_id": pid,
                "trial": t,
                "stimulus": rng.choice(["left", "right"]),
                "correct": correct,
                "rt_ms": "" if rt is None else int(round(rt)),
            })

    # One data-entry slip: sleep in minutes typed into the hours column.
    slip = rng.choice([p for p in participants if p["sleep_hours"] != ""])
    slip["sleep_hours"] = int(slip["sleep_hours"] * 60)

    return participants, trials


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default_out = os.path.join(here, "..", "examples", "sleep-study", "data")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--out", default=default_out)
    args = ap.parse_args()

    participants, trials = generate(args.seed)
    os.makedirs(args.out, exist_ok=True)
    write_csv(os.path.join(args.out, "participants.csv"), participants)
    write_csv(os.path.join(args.out, "trials.csv"), trials)
    print("Wrote %d participants and %d trials to %s (seed %d)"
          % (len(participants), len(trials), os.path.normpath(args.out), args.seed))


if __name__ == "__main__":
    main()
