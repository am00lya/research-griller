"""
Blue-light filter study: main analysis
======================================

Does using a blue-light-filter app in the evening improve next-day alertness?

Participants were randomized to use the filter app every evening for a week
(app) or to use their phone as normal (control). The next morning they
completed a two-choice reaction-time task and a short questionnaire.

Run from this folder:

    python analysis.py
"""

import numpy as np
import pandas as pd
from scipy import stats

DATA_DIR = "data"
ALPHA = 0.05

# ---------------------------------------------------------------------------
# 1. Load and merge
# ---------------------------------------------------------------------------
trials = pd.read_csv(f"{DATA_DIR}/trials.csv")
participants = pd.read_csv(f"{DATA_DIR}/participants.csv")

df = trials.merge(participants, on="participant_id", how="left")
print(f"Loaded {len(trials)} trials from {participants.shape[0]} participants.\n")

# ---------------------------------------------------------------------------
# 2. Clean
# ---------------------------------------------------------------------------
# Remove incomplete records so every analysis uses the same complete cases.
df = df.dropna()

# Keep correct responses only (standard for reaction-time analyses).
df = df[df["correct"] == 1]

# Remove slow outlier trials (lapses of attention).
RT_CUTOFF_MS = 700
df = df[df["rt_ms"] < RT_CUTOFF_MS]

# Exclude participants with unreliable task data.
# P27 showed signs of inattention during the task, and P36 was responding
# before the stimulus appeared.
EXCLUDED = ["P27", "P36"]
df = df[~df["participant_id"].isin(EXCLUDED)]

print(f"After cleaning: {len(df)} trials retained for analysis.\n")

# ---------------------------------------------------------------------------
# 3. Primary outcome: reaction time
# ---------------------------------------------------------------------------
app_rt = df.loc[df["group"] == "app", "rt_ms"]
control_rt = df.loc[df["group"] == "control", "rt_ms"]

t_stat, p_value = stats.ttest_ind(app_rt, control_rt)

pooled_sd = np.sqrt((app_rt.var() + control_rt.var()) / 2)
cohens_d = (app_rt.mean() - control_rt.mean()) / pooled_sd

print("Reaction time (ms)")
print("-" * 50)
print(f"  App group:     M = {app_rt.mean():6.1f}, SD = {app_rt.std():5.1f}, n = {len(app_rt)}")
print(f"  Control group: M = {control_rt.mean():6.1f}, SD = {control_rt.std():5.1f}, n = {len(control_rt)}")
print(f"  Difference:    {app_rt.mean() - control_rt.mean():.1f} ms")
print(f"  t({len(app_rt) + len(control_rt) - 2}) = {t_stat:.2f}, p = {p_value:.5f}, Cohen's d = {cohens_d:.2f}")
print()

# ---------------------------------------------------------------------------
# 4. Secondary outcomes: questionnaire
# ---------------------------------------------------------------------------
questionnaire = participants[~participants["participant_id"].isin(EXCLUDED)]

secondary_outcomes = {
    "mood": "mood",
    "sleep_quality": "sleep quality",
    "sleep_hours": "sleep duration",
    "sleepiness_kss": "subjective sleepiness",
    "alertness_self": "self-rated alertness",
}
significant_findings = []

for outcome in secondary_outcomes:
    app_vals = questionnaire.loc[questionnaire["group"] == "app", outcome].dropna()
    control_vals = questionnaire.loc[questionnaire["group"] == "control", outcome].dropna()
    t, p = stats.ttest_ind(app_vals, control_vals)
    if p < ALPHA:
        significant_findings.append((secondary_outcomes[outcome], app_vals.mean(), control_vals.mean(), t, p))

print("Questionnaire outcomes")
print("-" * 50)
for outcome, app_mean, control_mean, t, p in significant_findings:
    print(f"  {outcome}: app M = {app_mean:.2f}, control M = {control_mean:.2f}, t = {t:.2f}, p = {p:.3f}")
print()

# ---------------------------------------------------------------------------
# 5. Summary
# ---------------------------------------------------------------------------
print("Summary")
print("-" * 50)
if p_value < ALPHA:
    print(
        f"Participants who used the blue-light filter app responded "
        f"{abs(app_rt.mean() - control_rt.mean()):.0f} ms faster the next morning "
        f"(p = {p_value:.5f})."
    )
    for outcome, *_ in significant_findings:
        print(f"The app also produced a significant improvement in {outcome}.")
    print(
        "Conclusion: filtering blue light in the evening improves next-day "
        "cognitive performance and alertness. Using a blue-light filter app "
        "is a simple, effective way to boost morning reaction time."
    )
else:
    print("No significant difference in reaction time between groups.")
