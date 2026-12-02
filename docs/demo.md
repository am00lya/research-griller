# Demo script: a mock defense and a grill session

> **Spoiler warning.** This script reveals the problems planted in the bundled
> example, `examples/sleep-study`. If you want to try the mock defense
> yourself, do that first, using the quick start in the [README](../README.md),
> and come back to this page afterwards.

This is an illustrative script, not captured output. The model's wording varies
from run to run, and a real session can take a different path. Use the script
to present the plugin or to follow along.

The script follows the product's rule that every number shown comes from code
that actually ran. Every number on this page comes from the example itself:

- Numbers quoted from `examples/sleep-study/results.txt`, the output of the
  example's `analysis.py`, are marked with that source.
- Numbers in output blocks were produced by running the code shown against the
  example's CSV files. The participant-level result matches the reference
  numbers in `docs/example-answer-key.md`.
- Line numbers refer to `examples/sleep-study/analysis.py`.

If the example data or `analysis.py` changes, rerun the code and update every
number here.

## Setup

1. Install the plugin as the [README](../README.md#install) describes.

2. Copy the example to a folder outside the repository. Inside the repository,
   the notes would land in the plugin's own folder and the agent could read the
   answer key and the data generator. Replace `/path/to/sleep-study-copy` with
   any folder outside the repository:

   ```sh
   cp -R /path/to/research-griller/examples/sleep-study /path/to/sleep-study-copy
   ```

3. Start Claude Code in the copy:

   ```sh
   cd /path/to/sleep-study-copy
   claude
   ```

Part 2 runs Python code, so you need Python 3 with `pandas` and a version of
`scipy` whose t-test result has a `confidence_interval()` method.

## Part 1: Mock defense of the example analysis

The presenter plays the undergraduate who owns the analysis and presents it at
lab meeting next week.

### Start the defense

Type:

```text
/research-griller:defend
```

The agent asks three questions with pickers. Choose:

- **Scope**: **Whole project**
- **Format**: **Committee**
- **Length**: **5 questions**

There's no `.research-griller/` folder yet. The agent creates one only now that
the setup is settled and it has something to record, with grilling off, and
says in one line that live coaching stays off unless you run
`/research-griller:grill`.

Before it opens the data files or `results.txt`, the agent asks the
data-handling question. Choose **Open**: the example data is synthetic.

The agent then reads the README, `analysis.py`, and `results.txt`, inspects the
data's structure with short read-only code, updates `analysis-map.md`, and
privately drafts its questions. It doesn't run `analysis.py`. One of its
structural checks counts the participants before and after line 36:

```text
participants before dropna(): 40
participants after dropna(): 34
```

This count depends on missing values, not on reaction times, so it's a
structural fact the agent may print during a defense.

### The opener

> **Agent:** Committee format, whole project, five questions. I'll ask one
> question at a time and won't say how answers went until the notes at the end.
> "I don't know" is a fine answer. Say "explain" to have me explain the current
> point, "pause" to stop the defense, or "stop" to go to the notes.
>
> Walk us through the pipeline: what goes in, what happens to it, and what
> comes out.
>
> **You:** We load the trial file and the participant file and merge them. Then
> we clean the data: drop incomplete records, keep correct responses, drop slow
> trials over 700 ms, and exclude two participants with bad task data. Then a
> t-test on reaction time between the app and control groups, and t-tests on the
> questionnaire. The app group was 26 ms faster, p = 0.00001.

In Committee format the opener doesn't count toward the five questions.

### Question 1: what one observation is

> **Agent:** Line 59 runs `stats.ttest_ind(app_rt, control_rt)`, and
> `results.txt` reports n = 465 and n = 453 with t(916). What is one observation
> in this test?
>
> **You:** A trial. 918 trials is a lot of data, so the test has good power.

The answer is vague about what the test assumes, so the agent asks a follow-up
that puts a fact in front of the student without supplying the next step:

> **Agent:** The README says 40 participants were randomly assigned to `app` or
> `control`. How do those 40 participants relate to the 918 observations in this
> test?
>
> **You:** I'm not sure.

The agent records the answer and moves on. It doesn't say whether the answer
was right.

### Question 2: line 36

> **Agent:** Next, the cleaning. Line 36 calls `df.dropna()` on the merged trial
> and questionnaire table. Printed this session: the table has trials from 40
> participants before that line and 34 after. What does that line drop, and why?
>
> **You:** I don't know. The AI wrote that part.

"I don't know" gets no follow-up, no reassurance, and no hint. The agent goes to
the next question.

### Question 3: the participant exclusions

> **Agent:** Lines 45 to 49 exclude P27 and P36 by name, with a reason given for
> each. What was the exclusion rule, and when was it set?
>
> **You:** P27 wasn't paying attention and P36 was pressing before the arrow
> appeared. I decided after looking at their data.
>
> **Agent:** What threshold makes a participant inattentive in this analysis?
>
> **You:** There isn't a number. They just looked off.

### Question 4: the questionnaire tests

> **Agent:** Lines 86 to 90 loop over the questionnaire outcomes, and
> `results.txt` shows one of them, subjective sleepiness, with p = 0.023. How
> many tests did this section run, and what does the output show of them?
>
> **You:** Five. Only sleepiness came out significant, so that's the one in the
> results. What's wrong with that?
>
> **Agent:** Every answer is covered in the notes at the end. Say "explain" if
> you want it now.
>
> **You:** explain

The agent stops and explains, with two callouts:

> **Concept**: Each test at alpha .05 has its own chance of a false positive.
> Run several and the chance that at least one comes out under .05 by chance
> grows with the number of tests. A reader who sees only the one that passed
> can't account for that.
>
> **Why it matters for your claim**: The summary presents sleepiness as an
> effect of the app. A reader of `results.txt` can't tell that it was one of
> five tests, or that the other four were left out because of their p-values.
>
> Continue with the next question?

The agent records the verdict from what the student said before asking, marks
the row "explained during the defense", and doesn't quiz the student on it.

### Question 5: the conclusion

> **Agent:** The script prints: "filtering blue light in the evening improves
> next-day cognitive performance and alertness." What in this analysis licenses
> that sentence?
>
> **You:** It was a randomized experiment, so the app caused the difference.
>
> **Agent:** The outcome is reaction time on one two-choice task, on one
> morning. What does "cognitive performance" cover in that sentence?
>
> **You:** I guess just this task.

### Defense notes

The length is reached, so the agent gives the notes. The shape follows
`skills/defend/defense.md`. The notes describe the problems and what they cost
the claim. They don't give a corrected result or estimate one.

> **Defense notes**
>
> Committee · whole project · 5 questions · [date]
>
> | # | Question | Verdict | What was missing |
> | --- | --- | --- | --- |
> | 1 | What one observation is in the t-test (line 59, t(916)) | Open | How the 918 trials relate to the 40 randomized participants. |
> | 2 | What `dropna()` drops and why (line 36; 40 to 34 participants) | Open | What the line removes. |
> | 3 | The rule for excluding P27 and P36 (lines 45 to 49) | Partly | A rule stated in advance and applied to everyone. |
> | 4 | How many questionnaire tests ran and what the output shows (lines 86 to 90) | Partly (explained during the defense) | What reporting one of five tests does to the claim. |
> | 5 | What licenses the conclusion (lines 112 to 116) | Partly | The gap between one task on one morning and "cognitive performance". |
>
> **Fix before you present**
>
> **Problems in the analysis.**
>
> 1. **Trials treated as independent** (line 59; `results.txt`: t(916)). The
>    test counts 918 trials as independent observations, but trials from one
>    person share that person's baseline speed, and the 40 participants are what
>    was randomized. The standard error and the p-value come out too small. You
>    need to decide on the unit of analysis.
> 2. **`dropna()` removes whole participants** (line 36; printed: 40 to 34
>    participants). After the merge, a missing questionnaire answer removes all
>    of that person's trials, even when their reaction times are valid.
>    Participants leave the reaction-time analysis without anyone deciding it.
> 3. **Exclusions by name, decided after looking** (lines 45 to 49). P27 and
>    P36 are removed by name, with no threshold, after the data were seen. You
>    need a rule, applied to everyone in both groups.
> 4. **Slow-trial cutoff without a source** (lines 42 to 43) (not asked). The
>    700 ms cutoff has no stated basis or timing.
> 5. **Questionnaire tests reported selectively** (lines 86 to 90). Five tests
>    run, and only those under .05 are printed and claimed as effects.
> 6. **Caffeine loaded and never used** (line 27 onward) (not asked). The data
>    include morning caffeine, which can affect reaction time, but there's no
>    look at balance between groups and no decision about adjustment.
> 7. **Conclusion broader than the design** (lines 112 to 116). One task, one
>    morning, one sample, and a general causal claim about cognitive
>    performance.
>
> **Gaps in your explanation.**
>
> 1. **Unit of analysis** (line 59). You need to be able to say what was
>    randomized and what that means for what counts as an observation.
> 2. **What line 36 does** (line 36). You need to be able to say what the code
>    drops, whoever wrote it.
>
> To work on any of these, run `/research-griller:grill`. To go deeper on any
> row now, ask.

The agent then writes a summary of the session under `## Defense sessions` in
`.research-griller/progress.md`. It doesn't write to `decisions.md` and it
hasn't changed any file in the project.

## Part 2: Redo the reaction-time comparison with grill

### Start grill

Type:

```text
/research-griller:grill
```

The profile that `defend` created is paused, so the agent sets
`Grilling: active` and asks only the onboarding questions the profile doesn't
answer yet. Data handling is already recorded as Open. Answer:

- **Starting point**: **Existing project**. The agent inspects the project
  without opening `results.txt` or the data, and shows a short summary of the
  analysis map for you to correct. It then asks whether you have already seen
  the results the code produced. Answer `Yes, I've read results.txt.` That
  answer sets the timing of every decision logged in this project.
- **Experience**: **Some experience**
- **Field and tools**: `Cognitive psychology, Python with pandas and scipy.`
- **Goal**: **Prepare to present**
- **Setup**: **Use defaults**

### Ask for the work

> **You:** I want to redo the reaction-time comparison properly.

Before the first checkpoint, the agent inspects structure. This needs no
checkpoint, and it prints nothing about reaction times:

```text
trials.csv rows: 1280
participants in trials.csv: 40
trials per participant (min, max): 32 32
participants per group:
group
app        20
control    20
missing values per column, trials.csv:
participant_id     0
trial              0
stimulus           0
correct            0
rt_ms             12
missing values per column, participants.csv:
participant_id    0
group             0
age               0
sex               0
caffeine_mg       2
sleep_hours       2
sleep_quality     2
sleepiness_kss    0
mood              0
alertness_self    1
participants with any missing value in participants.csv: 6
```

> ---
> **◆ Question checkpoint: what one data point is**
>
> Each of the 40 participants has 32 trials, and participants were randomized,
> 20 per group. How would you compare reaction time between the groups: what is
> one data point, and which participants are in?
>
> **You:** One data point is a participant. I'll average each person's trials
> and compare the 20 app means with the 20 control means. Everyone stays in.

The approach is defensible for this design, so the agent says what it commits
the student to and asks about the most consequential part still open:

> **Agent:** That makes the participant the unit, matching what was randomized,
> and keeps all 40. Which trials go into each person's mean?
>
> **You:** Correct responses only. Drop the timeouts, which have no reaction
> time. Drop anything under 150 ms, because nobody can respond to the arrow that
> fast, so those are anticipations. No upper cutoff.
>
> **Agent:** And the test on the 40 means?
>
> **You:** Welch's t-test, two-sided.

Two dimensions that could change the conclusion here haven't come up, so the
agent asks about them, one at a time, before showing a plan:

> **Agent:** The README describes `caffeine_mg` as caffeine consumed that
> morning before the task, and it's loaded at line 27 but never used. What role,
> if any, does it play in this comparison?
>
> **You:** None in this test. I didn't plan it as a covariate before I saw the
> results, so adding it now would be one more choice made after the fact. I'll
> look at balance on caffeine separately.
>
> **Agent:** What result would you count as support for the app making people
> faster?
>
> **You:** A difference favoring the app whose 95% confidence interval excludes
> zero.
>
> **Agent:** Before the plan: what result do you expect, and what would surprise
> you?
>
> **You:** After the defense, I expect no real difference. A clear advantage for
> the app would surprise me.

### Plan checkpoint

The student said during onboarding that they had read `results.txt`, so the
agent states the consequence once:

> **Agent:** You've already seen the reaction-time result in `results.txt`, so
> these decisions are logged as made after seeing outcome data, and this
> analysis is recorded as exploratory. The original analysis stays in the
> record.
>
> ---
> **◆ Plan checkpoint: participant-level reaction-time comparison**
>
> **Your plan**
>
> - Question: does mean reaction time differ between the app and control
>   groups?
> - Unit: the participant. One mean reaction time per person.
> - Inclusion: all 40 randomized participants.
> - Trials in each mean: correct responses, with a reaction time, of 150 ms or
>   more. No upper cutoff.
> - Method: Welch's t-test, two-sided, on the participant means.
> - Covariates: none in this test; balance on caffeine to be looked at
>   separately.
> - Support: a difference favoring the app whose 95% confidence interval
>   excludes zero.
>
> **Logged as**: after seeing outcome data, exploratory.
>
> **Proposed additions**
>
> | Detail | Proposal | Why it matters |
> | --- | --- | --- |
> | Script | New file `rt_participant_level.py`; `analysis.py` unchanged | Keeps the original analysis in the record. |
> | Counts | Print the trial count after each step | The Run report needs n before and after each exclusion. |
>
> **Your prediction**: no real difference; a clear advantage for the app would
> surprise you.

The agent opens a picker, header `Plan`, "Confirm this plan?" Choose **Confirm
plan**. The agent appends five entries to `decisions.md` (unit of analysis,
trial inclusion, test, covariates, and what counts as support), each with
`Proposed by: student`, `Timing: after seeing outcome data`, and
`Status: exploratory`. The prediction isn't a decision, so it gets no entry; it
is recorded with the planned analysis in `analysis-map.md`. Confirming doesn't
run anything, so the Run checkpoint follows in the same reply:

> ---
> **◆ Run checkpoint: participant-level comparison**
>
> - **Files**: creates `rt_participant_level.py`. No other file changes.
> - **Data read**: `data/trials.csv` (`participant_id`, `correct`, `rt_ms`) and
>   `data/participants.csv` (`participant_id`, `group`).
> - **Outputs**: printed only. Nothing is written to disk.
> - **Not doing**: no questionnaire outcomes, no covariates, no other tests, no
>   changes to `analysis.py` or the data.

The agent opens a picker, header `Run`, "Run this step?" Choose **Run this
step**. The agent writes the script:

```python
"""Participant-level comparison of reaction time, app versus control."""
import sys

import pandas as pd
from scipy import stats

data_dir = sys.argv[1] if len(sys.argv) > 1 else "data"
trials = pd.read_csv(f"{data_dir}/trials.csv")
groups = pd.read_csv(f"{data_dir}/participants.csv")[["participant_id", "group"]]

print("Trials loaded:", len(trials))
kept = trials[trials["correct"] == 1]
print("After keeping correct responses:", len(kept))
kept = kept.dropna(subset=["rt_ms"])
print("After removing timeouts (no RT):", len(kept))
kept = kept[kept["rt_ms"] >= 150]
print("After removing responses under 150 ms:", len(kept))

means = (
    kept.groupby("participant_id")["rt_ms"].mean()
    .rename("mean_rt").reset_index()
    .merge(groups, on="participant_id")
)
print("Participants analyzed:", len(means))
print(means["group"].value_counts().to_string())

app = means.loc[means["group"] == "app", "mean_rt"]
control = means.loc[means["group"] == "control", "mean_rt"]
result = stats.ttest_ind(app, control, equal_var=False)
ci = result.confidence_interval()

print(f"Mean of participant means, app:     {app.mean():.1f} ms (n = {len(app)})")
print(f"Mean of participant means, control: {control.mean():.1f} ms (n = {len(control)})")
print(f"Difference (app minus control):     {app.mean() - control.mean():.1f} ms")
print(f"95% CI for the difference:          [{ci.low:.1f}, {ci.high:.1f}] ms")
print(f"Welch t({result.df:.1f}) = {result.statistic:.2f}, p = {result.pvalue:.3f}")
```

Then it runs `python3 rt_participant_level.py` in the project folder.

### Run report and output

> **◆ Run report: `rt_participant_level.py`**
>
> - **What ran**: `python3 rt_participant_level.py`
> - **n**: trials 1280 loaded; 1199 after keeping correct responses; 1199 after
>   removing timeouts; 1197 after removing responses under 150 ms. 40
>   participants analyzed, 20 per group.
> - **Deviations from the confirmed plan**: None.
> - **Assumption checks**: none run.
> - **Not yet verified**: the distribution of the participant means; balance
>   between groups on caffeine.

The output, as printed:

```text
Trials loaded: 1280
After keeping correct responses: 1199
After removing timeouts (no RT): 1199
After removing responses under 150 ms: 1197
Participants analyzed: 40
group
app        20
control    20
Mean of participant means, app:     497.4 ms (n = 20)
Mean of participant means, control: 488.9 ms (n = 20)
Difference (app minus control):     8.5 ms
95% CI for the difference:          [-48.6, 65.6] ms
Welch t(37.7) = 0.30, p = 0.765
```

### Interpretation checkpoint

The agent labels the lines without judging them: the difference line is the
estimate, and the line below it is the 95% interval for that estimate.

> ---
> **◆ Interpretation checkpoint: participant-level reaction-time difference**
>
> What does this say, and how sure can you be?
>
> **You:** The app group's average was 8.5 ms slower than control, not faster.
> But the interval runs from -48.6 to 65.6 ms, so the data fit anything from the
> app being 48.6 ms faster to 65.6 ms slower. p = 0.765.

The agent follows up one point at a time, starting with what the reading
skipped:

> **Agent:** How does this compare with the prediction you recorded?
>
> **You:** It matches. No clear advantage for the app.
>
> **Agent:** `results.txt` reports a difference of -26.0 ms with t(916) and
> p = 0.00001. This run reports 8.5 ms with t(37.7) and p = 0.765. Which
> decisions differ between the two analyses?
>
> **You:** The unit, the `dropna()` that removed whole participants, the two named
> exclusions, and the 700 ms cutoff.
>
> **Agent:** What does this result let you say about the app at lab meeting?
>
> **You:** That in this sample of 40 we found no reliable difference in reaction
> time. Not that the app has no effect, because the interval is wide.

When the student settles on that claim, the agent logs it in `decisions.md`
with stage `interpretation`. The original analysis and this one both stay in
the record.

From here, the student could take up the other items from the Defense notes in
the same way, for example the questionnaire tests or caffeine, each starting
with a Question checkpoint.
