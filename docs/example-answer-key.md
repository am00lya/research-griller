# Answer key: `examples/sleep-study`

For maintainers. Do not copy any of this into `examples/sleep-study/`: during
a mock defense the agent reads that folder, and the student is supposed to find
these problems under questioning.

## Ground truth

The data comes from `tools/make_example_data.py` (seed 853, standard library
only). In the generating process the app has **no effect** on reaction time or
on any questionnaire item: group is never an input when outcomes are drawn.
Participants differ a lot from each other (random intercept SD of about 55 ms),
and trials within a participant are correlated (AR(1) noise plus drift). The
intraclass correlation of log RT in the generated data is about 0.23, so with
about 30 trials per person the design effect is about 7.6: treating trials as
independent overstates the information by that factor.

Odd data built in:

| Participant | Group | What is odd |
| --- | --- | --- |
| P27 | app | "Lapser": 8 trials over 1 s. |
| P14 | control | "Lapser": 6 trials over 1 s. |
| P36 | control | "Anticipator": 8 responses under 170 ms, lower accuracy. |
| P15 | app | `sleep_hours` = 480 (minutes typed into the hours column). |
| P05, P13, P17, P21, P25, P39 | mixed | One or two missing questionnaire cells each. |

Caffeine really does speed reaction time a little in the generator (-0.08 ms
per mg), unrelated to group. By chance the groups are imbalanced on age (app
21.9, control 20.3 years, Welch p = .011) and somewhat on caffeine (app 101.8,
control 77.8 mg, p = .37). Age has no effect in the generator.

## Headline numbers

`analysis.py` as shipped (output in `examples/sleep-study/results.txt`):

| | Flawed analysis (`analysis.py`) | Appropriate analysis |
| --- | --- | --- |
| Unit | Trial | Participant |
| n | 918 trials from 32 participants (465 app, 453 control) | 40 participants (20 / 20), all randomized |
| Difference (app minus control) | -26.0 ms (app "faster") | +8.5 ms (app slightly slower) |
| Test | Student t on trials: t(916) = -4.47, p = 8.9e-6 (printed as 0.00001) | Welch t on participant mean RT: t(37.7) = 0.30, p = .765 |
| Effect size | d = -0.30 (trial SD) | n/a |
| Other checks | | Participant median RT: diff 0.2 ms, p = .994. Participant mean log RT: t = 0.27, p = .785. Mixed model, log RT ~ group + (1 \| participant), 1,197 trials, 40 participants: z = -0.28, p = .778. ANCOVA, participant mean RT ~ group + caffeine, n = 38: diff 0.4 ms, p = .990. |

"Appropriate" here means: all 40 randomized participants, correct trials only,
responses under 150 ms (anticipations) and no-response timeouts removed by a
rule stated in advance, one summary per participant, group compared at the
participant level (or a mixed model with a participant random intercept).

What each flaw contributes (each row changes one thing relative to `analysis.py`):

| Variant | Result |
| --- | --- |
| `analysis.py` as is | trials, diff -26.0 ms, t(916) = -4.47, p = 8.9e-6 |
| Same rows, but one mean per participant | 32 participants, diff -26.8 ms, t(30) = -1.28, p = .211 |
| Mixed model on the same rows | 918 trials, 32 participants, z = 1.28, p = .201 |
| No `dropna()` across all columns (only drop missing RT) | trials, diff **+6.1 ms**, t(1094) = 1.08, p = .28 |
| No participant exclusions | trials, diff -24.4 ms, t(967) = -4.19, p = 3e-5 |
| No 700 ms cutoff | trials, diff -44.1 ms, t(954) = -3.03, p = .0025 |
| Mixed model, all 40, with the same 700 ms cutoff | diff -2.8 ms (control faster), z = -0.13, p = .894 |

So the trial-level test is what turns noise into a tiny p-value, and the
`dropna()` is what produces the direction: the six participants it silently
removes happen to cancel the app group's apparent advantage. The cutoff and the
exclusions are real methodological problems but barely move the result in this
dataset; they are there to be questioned, not because they drive the finding.

## The planted problems

Line numbers refer to `examples/sleep-study/analysis.py`.

### 1. Trials treated as independent observations (pseudoreplication)

**Where:** lines 56-59 (pools all trials per group and runs `stats.ttest_ind`
on them); the degrees of freedom printed at line 69 (`t(916)`); Cohen's d on
trial-level SDs at lines 61-62.

**Why it matters:** randomization happened at the participant level, so there
are 32 (or 40) independent units, not 918. Trials from the same person share
that person's baseline speed. Counting each trial as independent shrinks the
standard error by roughly the square root of the design effect (about 2.8x
here) and turns a participant-level p of .21 into 9e-6. The effect size is also
on the wrong scale.

**Strong answer:** "The unit of randomization is the participant, so the test
has to be at that level. I'd average each person's trials and compare the 40
means, or fit a mixed model with a random intercept per participant. When I do
that the difference is about 8 ms the other way and p is around .77. The
trial-level p-value is not evidence of anything."

**Questions that should surface it:** What is your n? What was randomized?
Where does 916 degrees of freedom come from? Are two trials from the same
person independent?

### 2. Arbitrary slow-trial cutoff, and exclusions decided after looking

**Where:** cutoff at lines 41-43 (`RT_CUTOFF_MS = 700`); participant exclusions
at lines 45-49 (`EXCLUDED = ["P27", "P36"]`), carried into the questionnaire
analysis at line 75.

**Why it matters:**

- 700 ms has no stated source. It removes 52 correct trials (27 app, 25
  control). A different cutoff gives a different answer (no cutoff: -44 ms).
  Any choice made after seeing the data is a researcher degree of freedom.
- The exclusions name two people rather than applying a rule. P27 (app) is
  dropped for "inattention" with 8 lapses, while P14 (control) with 6 lapses is
  kept. P36 (control) is dropped for anticipations, which is a reasonable
  reason, but no threshold was set in advance and nobody checked whether anyone
  else met it. Excluding by name after seeing the data invites asymmetric
  treatment of the arms.

**Strong answer:** "I don't have a pre-specified rule for that cutoff; I
should have one, ideally from the task literature, written down before
looking at group differences, and I should show the result is the same with
other reasonable cutoffs. For participants, I'd set a rule like 'exclude anyone
with more than X% anticipations or accuracy below Y%', apply it to everyone
blind to group, and report the analysis with and without exclusions. As it
stands I can't justify keeping P14 and dropping P27."

**Questions that should surface it:** Why 700? When did you choose it? How many
trials did it remove, and from which group? Why these two participants? Would
you have excluded them if they were in the other arm? Does anyone else meet the
same criterion?

### 3. `dropna()` across all columns discards valid reaction times

**Where:** lines 35-36 (`df = df.dropna()` on the merged trial + questionnaire
table). The comment at line 35 claims it keeps analyses on "the same complete
cases", but the questionnaire analysis (line 75) uses a different table anyway.

**Why it matters:** after the merge, every trial row carries all of that
participant's questionnaire answers. Any participant with one missing
questionnaire cell loses all 32 trials, even though their reaction times are
fine. Six participants (P05, P13, P17 control; P21, P25, P39 app) are dropped,
192 trials, 184 of them correct responses with valid RTs. The printout only
says "918 trials retained", so the loss is invisible. This single line is what
gives the app its advantage: without it the trial-level difference is +6 ms
and p = .28.

**Strong answer:** "That line throws out whole participants because they
skipped an unrelated questionnaire item. Missing caffeine or mood has nothing to
do with whether their reaction times are usable. I should only drop rows
missing the variables a given analysis needs, report how many participants each
analysis uses, and check whether the dropped people differ. When I keep them,
the effect disappears."

**Questions that should surface it:** How many participants are in the RT
analysis? Where did the other 8 go? What does `dropna()` drop here? Which
columns can be missing?

### 4. Several outcomes tested, only the significant one reported

**Where:** lines 77-96. Five outcomes are tested in the loop (lines 86-91),
line 90 keeps only those with p < .05, lines 95-96 print only those, and the
summary at lines 110-111 claims them as effects of the app.

**Why it matters:** with five tests at alpha .05, the chance of at least one
false positive is up to about 23% (less if the outcomes are correlated, as these
are). Only `sleepiness_kss` is printed
(p = .023); the other four are invisible in `results.txt`. With a Holm
correction across the five, KSS is p = .116. Nothing was designated as primary
in advance. Bonus: `sleep_hours` includes P15's value of 480, so that test is
also contaminated by a data-entry error nobody checked (with it set to missing,
p = .78).

All five, as the script runs them (P27 and P36 excluded):

| Outcome | App | Control | t | p | Holm p |
| --- | --- | --- | --- | --- | --- |
| mood | 6.95 | 6.16 | 1.25 | .218 | .871 |
| sleep_quality | 6.28 | 5.83 | 0.84 | .408 | .889 |
| sleep_hours | 34.62 | 6.74 | 1.06 | .296 | .889 |
| sleepiness_kss | 4.42 | 5.32 | -2.37 | .023 | .116 |
| alertness_self | 6.05 | 5.83 | 0.38 | .703 | .889 |

(All 40 participants: KSS p = .017, Holm p = .087.)

**Strong answer:** "I tested five questionnaire outcomes and the script only
shows the one that came out under .05. I need to report all five, say which
outcome was primary before the study, and correct for multiple comparisons. With
a Holm correction KSS isn't significant. I also need to fix the 480 in
sleep_hours before reporting anything about sleep duration."

**Questions that should surface it:** Which questionnaire outcomes did you
measure? Which did you test? Why is only one in the results? Was KSS your
planned secondary outcome?

### 5. Covariate ignored, baseline balance never checked

**Where:** nowhere, which is the point. `caffeine_mg`, `age` and `sex` are
loaded at line 27 and never used; there is no balance table before the primary
test in section 3 (line 53 onward).

**Why it matters:** with 20 per arm, chance imbalances are common. Here the app
group is older (21.9 vs 20.3, p = .011) and drank more caffeine (101.8 vs 77.8
mg). Caffeine does speed RT in the generator, so in a different draw it could
manufacture or hide a group difference. Adjusting for a pre-specified,
prognostic covariate like caffeine also improves precision. (In this dataset,
ANCOVA with caffeine gives diff 0.4 ms, p = .990.) Note: testing baseline
differences for significance is not itself the remedy in a randomized trial;
the point is to describe balance and pre-specify adjustment for known
prognostic variables.

**Strong answer:** "I didn't look at whether the groups were comparable. The
app group drank about 24 mg more caffeine on average and caffeine affects
reaction time, so I should report a baseline table and adjust for caffeine as a
pre-planned covariate. Adjusted, the difference is essentially zero."

**Questions that should surface it:** Were the groups comparable at baseline?
What else affects morning reaction time? You collected caffeine intake; what
did you do with it?

### 6. Causal, general conclusion

**Where:** lines 104-116, especially 112-116 ("filtering blue light in the
evening improves next-day cognitive performance and alertness... a simple,
effective way to boost morning reaction time") and line 111 ("The app also
produced a significant improvement in ...").

**Why it matters:** even if the effect were real, one small undergraduate
sample, one task, one morning, and an unblinded app manipulation do not support
"improves cognitive performance" in general. The statement also turns a
trial-level mean difference into a per-person claim ("responded 26 ms faster").
Randomization licenses a causal claim about this sample and this measure only
if the analysis is right, and here it is not.

**Strong answer:** "The most I could say, with a correct analysis, is that in
this sample of 40 students we found no reliable difference in reaction time the
morning after a week of using the app. Reaction time on one task isn't
'cognitive performance', and participants knew which group they were in, so
self-reports like sleepiness are open to expectation effects."

**Questions that should surface it:** What exactly did you measure? Who were
the participants? Would you say this generalizes? Could participants tell which
group they were in?

## How the seed was picked (fragility)

The search re-implemented `analysis.py` (with the post-hoc exclusions defined as
"the app-group lapser plus the control-group anticipator" for each seed) and
the participant-level analysis, then scanned seeds 1-2,000 with the final
parameters. Acceptance criteria: flawed trial-level p < .01 favoring the app;
participant mean and median RT p > .2 (all 40); participant-level p > .1 even on
the student's own rows; at least one questionnaire outcome at .01 < p < .05 in
the "app is better" direction.

- Flawed RT result alone (p < .01, favoring the app, participant-level null):
  267 of 2,000 seeds (13%). Over seeds 1-1,000, the trial-level test gave
  p < .05 in 58% of seeds (28% favoring the app), against 1.6% for the
  participant-level test. So the pseudoreplication false positive is robust,
  not a fluke of this seed.
- All criteria including a "significant" favorable secondary outcome: 17 of
  2,000 seeds (0.85%). That secondary-outcome condition is what makes the exact
  printout seed-specific.
- 853 was chosen from the 17 because its flawed p is among the smallest and the
  appropriate analysis points the other way, which makes the contrast vivid.
- Before settling on the final parameters, about 1,900 seeds were scanned with
  a higher missing-data rate (3.5% per cell, which removed 6-10 participants
  under `dropna()`); it was lowered to 2% to make the loss less extreme.

Changing any parameter in the generator changes the random stream. If you do,
rerun the search, update `EXCLUDED` in `analysis.py`, regenerate
`results.txt`, and redo every number in this file.

## Reproducing the numbers

- `python3 tools/make_example_data.py` regenerates the CSVs byte-for-byte.
- `cd examples/sleep-study && python3 analysis.py` reproduces `results.txt`
  (verified identical with pandas 3.0.5 / scipy 1.17.1 and with pandas 3.1.2 /
  scipy 1.18.1).
- The appropriate-analysis numbers above came from a verification script using
  pandas, scipy and statsmodels 0.15.0 (mixed models: `statsmodels.formula.api.
  mixedlm`, REML; Holm: `statsmodels.stats.multitest.multipletests`). That
  script was kept outside the repository.
