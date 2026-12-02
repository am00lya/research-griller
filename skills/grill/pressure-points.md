# Pressure points

This is a reference for finding the places where a research analysis is most
likely to be wrong, or hardest to defend. It is organized by stage of the
analysis. Each entry is an angle: what to look for in the student's own
material, and why it matters for the conclusion. These are not quiz questions to
recite. A good question comes from applying an angle to something specific in
front of you: a line of code, a number in the output, a sentence in the draft, a
figure.

## How to use it

**Anchor every pressure point in evidence.** "How did you handle missing data?"
is generic and easy to answer vaguely. "Line 31 of `clean.py` drops any row with
a missing value, and the printed counts show 18% of rows missing mood score; who
are those people?" is a question the student has to think about. If you cannot
point to the evidence, you have a hunch, not a pressure point; look first.

**Rank by how much the conclusion depends on it.** A problem that could reverse
the main finding comes before one that would change the third decimal place. A
problem in the primary analysis comes before one in a robustness check. Most
analyses have one to three points that carry most of the risk; find those rather
than covering every stage.

**Ask one at a time.** Pick the most consequential point, ask, and listen. The
answer often settles or reshapes the next one.

**Separate real problems from explanation gaps.** Sometimes the analysis is fine
and the student cannot yet say why; sometimes the student explains confidently
and the code does something else. Both matter, but they need different fixes,
and the student should know which one they have. Check what the student says
against what the code does.

**Accept defensible answers.** The goal is not the answer you would have given.
An approach that is defensible for this design, stated with a reason, has
answered the pressure point even when you would have chosen differently.

**Don't hand over the answer.** A pressure point opens a question for the
student. The failure mode it targets can be named concretely, in their data,
without also prescribing the fix.

## Question and design

- **The estimand.** What quantity, in what population, compared against what?
  Look for a question stated as a topic ("effect of sleep on mood") rather than a
  quantity. A vague estimand lets any result count as an answer.
- **What would count as support, and as a disconfirmation.** If no result would
  have counted against the hypothesis, the analysis cannot test it. Check
  whether the student's prediction and their criterion for support were stated
  before the result.
- **Unit of analysis versus unit of randomization or sampling.** Look at what
  was assigned or sampled (participants, classrooms, sites, plots) and what one
  row is. When they differ, the effective sample size is the number of assigned
  units, not rows.
- **Design and causal language.** Was the predictor manipulated or observed?
  Look for causal verbs ("improves", "leads to", "drives") resting on
  observational data, and for what would have to be true for them to hold.
- **Comparison group.** Against what is the treatment compared, and could the
  comparison differ in more than the treatment (attention, timing, expectations,
  who chose to be in it)?
- **Confounding and selection.** What else differs between the groups being
  compared? How did units get into the sample and into each condition? Look at
  recruitment, attrition, and eligibility rules.
- **Power and planned sample size.** Was the sample size set in advance, and on
  what basis? A null result from a small sample says little; a large sample makes
  trivial effects significant. Look for optional stopping: data collection that
  ended when the result looked good.
- **Measurement validity.** Does the measured variable capture the construct in
  the claim? Look at how the outcome was operationalized and whether a different,
  equally reasonable measure could tell a different story.

## Data

- **Provenance and versions.** Which file is the analysis actually reading, and
  is it the right version? Look for multiple similar files, manual edits, and
  data that was cleaned somewhere outside the code.
- **What a row is.** Duplicates, multiple rows per unit, long versus wide format,
  rows that are summaries of other rows.
- **Merges and joins.** Check row counts before and after each merge. Silent
  row gains (duplicated keys) and losses (non-matching keys) change n without
  anyone deciding it.
- **Missing data.** How much, in which variables, and does missingness differ by
  condition? Look for listwise deletion done silently by a modeling function, and
  for missing values coded as numbers (-99, 999, 0).
- **Exclusions.** Every rule, when it was set, and n before and after each.
  Rules set after seeing outcomes, and rules applied to one condition only, are
  the ones to probe hardest.
- **Outliers.** How they are defined, whether the definition was set before
  seeing results, and whether results change with and without them. Distinguish
  impossible values (errors) from extreme but possible ones (data).
- **Coding and recodes.** Reverse-scored items, category collapses, cut points
  that turn a continuous variable into groups, and units (seconds or
  milliseconds, hours or minutes). Look for recodes whose cut points are not
  justified outside the data.
- **Invalid values.** Values outside the measure's possible range, impossible
  dates, IDs that appear in the wrong condition.

## Method

- **Fit between model and design.** Does the model reflect how the data were
  generated: repeated measures, nesting, clustering, matching, time order? A
  model that ignores dependence produces standard errors that are too small.
- **Assumptions that matter here.** Not a checklist of every assumption, but the
  ones this data threatens: independence with repeated measures, constant
  variance with very unequal groups, linearity with bounded or skewed outcomes,
  distributional assumptions with small samples. Ask what was checked and what
  would happen if it failed.
- **Outcome type.** Counts, proportions, ordinal scales, bounded scores and
  durations often break the assumptions of a linear model. Look at the outcome's
  type and the model's family.
- **Defaults nobody chose.** Two-sided or one-sided, Welch or Student, type of
  sums of squares, reference level, handling of missing values, random seed.
  Ask whether each was a choice.
- **Covariates.** Why each one is in or out, and when that was decided. Watch for
  covariates measured after treatment (which can absorb the effect being
  estimated), covariates selected because they improved the result, and
  colliders.
- **Transformations.** Why this transformation, decided when, and what the
  coefficient now means on the original scale.
- **Model selection.** If several models were tried, how the reported one was
  chosen, and whether the others are reported.

## Inference

- **Effect size and its uncertainty.** What is the estimate in meaningful units,
  and how wide is the interval? A p-value alone answers neither question.
- **What the p-value does and does not say.** Look for p read as the probability
  that the hypothesis is true, a non-significant result read as evidence of no
  effect, or a difference in significance read as a significant difference.
- **Multiplicity.** How many outcomes, subgroups, time points, model variants
  and tests were run in total, including those not in the draft? Was a
  correction applied, and was the family of tests defined in advance?
- **Confirmatory versus exploratory.** Which analyses were planned before the
  data were seen, and which came after? Are exploratory results presented with
  that label?
- **Robustness.** Does the result survive reasonable alternatives to the
  decisions it rests on: a different exclusion rule, a different but defensible
  model, with and without outliers? If it depends on one specific choice, that
  choice needs a strong defense.
- **Interactions and subgroups.** A claim that an effect differs between groups
  needs a test of the difference, not separate tests in each group.

## Interpretation

- **Claim versus evidence.** Put the sentence the student wants to write next to
  the output it rests on. Look for claims broader than the population sampled,
  causal claims from correlational designs, and certainty the interval does not
  support.
- **Practical significance.** Is an effect of this size meaningful in this field?
  Compare it with something the audience knows.
- **Alternative explanations.** What else could produce this pattern: confounds,
  selection, measurement artifacts, regression to the mean, demand effects,
  ceiling or floor effects?
- **The prediction.** How does the result compare with what the student expected
  before seeing it? Watch for hindsight: a result explained as expected that was
  not predicted.
- **The figure.** Does the figure show what the claim says? Look at what error
  bars represent, truncated axes, and whether the plotted unit matches the unit
  of analysis.
- **What is left out.** Null results, failed checks, and analyses that were run
  but not reported. A conclusion that depends on what is left out is weaker than
  it looks.

## Reproducibility

- **Can it be rerun from raw data?** Look for manual steps, hard-coded paths,
  intermediate files edited by hand, and notebook cells that only work when run
  out of order.
- **Does the code do what the methods say?** Compare the stated exclusion rules,
  model and n with the code and its printed output.
- **Randomness.** Seeds for anything stochastic (bootstraps, imputation, data
  splits, model training), and whether results change with the seed.
- **Environment.** Package versions, and functions whose defaults changed between
  versions.
- **The decision record.** Is every consequential choice written down with when
  and why it was made? A choice that lives only in the code, or only in someone's
  memory, is hard to defend.

## Machine-learning-style analyses

For analyses that fit predictive models and evaluate them on held-out data.

- **Leakage.** Any information from the test set reaching training:
  preprocessing (scaling, imputation, feature selection) fit on the full data
  before splitting, features that encode the outcome or are only available after
  it, and the same unit (participant, patient, site, time period) appearing in
  both training and test sets. Look at the order of operations in the code.
- **Splits that match the claim.** If the claim is about new people, new sites or
  future time points, the split has to hold out people, sites or later times.
  Random row splits on grouped or temporal data overstate performance.
- **Baselines.** Compare against the majority class, a simple model, or the
  existing approach. A complex model's accuracy means little without knowing what
  a trivial one achieves on the same split.
- **Tuning on the test set.** Hyperparameters, feature sets, thresholds or model
  choice selected by looking at test performance. The test set has to be touched
  once, at the end; tuning belongs in validation or cross-validation within the
  training data.
- **Metric choice.** Accuracy on imbalanced classes, a metric chosen after seeing
  several, a threshold chosen to look good. Ask which metric matches the use the
  model is meant for, and when that was decided.
- **Variance across runs.** One split and one seed is one draw. Look for
  performance reported without its spread across folds, seeds or resamples.
- **Interpretation of the model.** Feature importances and coefficients from a
  predictive model are not causal effects, and correlated features share or swap
  importance. Look for claims about mechanisms resting on them.
