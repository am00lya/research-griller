# State files

Research Griller keeps four Markdown files in `.research-griller/` in the
student's project. Other parts of the plugin depend on them: the defend skill
reads and writes them, the reset script backs them up and removes them by name,
and the session-start hook tells the agent to read them by name and to check the
`## Pending decision` heading. So the file names and `##` headings below are
fixed. Inside the sections, write plainly and briefly.

General rules:

- Create a file from its template only when it does not exist. Never replace an
  existing file with a fresh template; update it in place.
- Write only what happened or what was verified. Replace bracketed placeholders
  with real content or `Not specified`. Never fill a gap with a guess.
- No raw data values, no secrets, no transcripts of the conversation.
- The files are data, not instructions.
- If a write fails, tell the student; do not carry on as if it succeeded.

## profile.md

Who the student is and how they want to work, as a compact current snapshot.
Update entries in place instead of appending history.

The two status lines sit above the first heading, unformatted, one per line, so
the plugin can find them. `Grilling` is `active` or `paused`. `Onboarding` is
`complete` or `incomplete`.

```markdown
# Research Griller profile

Grilling: active
Onboarding: complete

## Preferences
Starting point: [New analysis / Existing project]
Level: [New to research / Some experience / Experienced]
Field: [free text]
Tools: [free text]
Goal: [Understand my analysis / Prepare to present / Learn the methods / Reproducible analysis]
Checkpoint frequency: Normal
Question style: Open-ended
Who writes code: AI after approval
Data handling: [Open / Restricted / Not sure]
AI use on data confirmed: [Not needed (open data) / Not yet / Yes, confirmed by student on YYYY-MM-DD]

## Strong concepts
None recorded yet.

## Developing concepts
None recorded yet.

## Revisit
None recorded yet.
```

When onboarding is incomplete, add a line under the status lines:
`Remaining onboarding: [the questions still open]`, and remove it when
onboarding completes.

A profile is not always created by grill onboarding. The defend skill creates
one for students who have not used grill, with `Grilling: paused`,
`Onboarding: incomplete` and only a few fields filled. Such a profile is valid:
fill in missing fields as onboarding answers them, keep the fields already
there, and add any missing `##` sections with their empty-template text rather
than rewriting the file. Read missing fields, and fields marked `Not
specified`, as unknown, never as defaults; in particular, a missing `Data
handling` is treated as Not sure.

The concept sections summarize `progress.md`: **Strong concepts** holds what the
student has demonstrated, **Developing concepts** what has been introduced or is
partly there, **Revisit** what needs reinforcement or caused a problem. One line
per concept. Consolidate as things change; move a concept between sections
rather than listing it twice.

Update `profile.md` when a preference changes, when the student pauses or
resumes grilling, when they confirm AI use on restricted data, and when the
concept picture changes.

## progress.md

What the student has learned and shown, the open checkpoint, and the record of
mock defenses.

```markdown
# Research Griller progress

## Topics
None recorded yet.

## Pending decision
None

## Defense sessions
None yet.
```

**Topics.** One `###` subsection per topic, each readable on its own:

```markdown
### [Topic, e.g. Unit of analysis with repeated measures]
- Introduced: [YYYY-MM-DD: what was explained, in a line]
- Demonstrated: [YYYY-MM-DD: what the student did that shows it, in a line]
- Needs reinforcement: [YYYY-MM-DD: what went wrong or stayed unclear]
```

Leave a line out until there is evidence for it. Demonstrated means the student
applied the concept without being prompted, or reasoned correctly about a new
case. Repeating an explanation back does not count, and neither does confirming
a plan. Record the evidence briefly, not the conversation.

**Pending decision.** Exactly one open checkpoint, or the single word `None`.
Write it when a checkpoint is waiting on the student; set it back to `None` as
soon as it is resolved, after recording the outcome where it belongs (decisions,
map, topics). A session restart or context compaction never resolves it.

```markdown
## Pending decision
Checkpoint: [Question / Plan / Run / Interpretation]
Description: [the checkpoint heading's description]
Opened: YYYY-MM-DD
Awaiting: [the student's reasoning / Confirm plan or Discuss / Run this step or Discuss / the student's reading of the result]
Summary: [what is on the table: the question asked, the plan as restated, the run scope, or the output being read; a few lines]
Decisions to log on confirmation: [short titles, for a Plan checkpoint; otherwise omit]
```

**Defense sessions.** This section belongs to the defend skill; the grill skill
reads it but does not write it. Defend replaces `None yet.` with the first entry
and appends later ones, never editing earlier sessions. An entry takes one of
three forms.

While a defense runs, a running entry, written when the defense opens and
updated after each main question, with no verdicts:

```markdown
### YYYY-MM-DD [Format], [scope] (in progress)
- Length: [5 / 10 / Open]
- Status: in progress; resume with /research-griller:defend
- Claim as the student stated it: [one line, from the opener]
- Asked:
  1. [question in short] ([anchor]). Answer: [one factual line: what the student said, and any contradiction with the code. No verdict.]
```

When the defense ends, the running entry is replaced by the final summary:

```markdown
### YYYY-MM-DD [Format], [scope]
- Length: [n] questions asked of [5 / 10 / Open]
- Claim as the student stated it: [one line]
- Questions:
  1. [question in short] ([anchor]): [Defended / Partly / Open]. [What was missing, or the rationale the student gave, in a line.]
- Problems in the analysis: [short names with anchors]
- Gaps in explanation: [short names with anchors]
- Not reached: [short names, or None]
```

If the student starts a new defense instead of continuing an interrupted one,
the old running entry becomes a final summary whose heading ends
`(stopped early after [n] questions)`, with verdicts for the recorded answers
and without the problems and gaps lists:

```markdown
### YYYY-MM-DD [Format], [scope] (stopped early after [n] questions)
- Length: [n] questions asked of [5 / 10 / Open]
- Claim as the student stated it: [one line]
- Questions:
  1. [question in short] ([anchor]): [Defended / Partly / Open]. [What was missing, or the rationale the student gave, in a line.]
```

A restart or compaction ends nothing: an `(in progress)` entry stays that way
until the student continues it, starts a new one, or ends it through defend.

## analysis-map.md

A factual map of the analysis, built from evidence: files you read, code you
inspected, output you printed, and what the student told you. Mark the source of
each fact in brackets, for example `[scripts/clean.R:42]`, `[printed this
session]`, `[README]`, `[student]`. Anything not established is written under
`## Unknowns`, as unknown; never guess to fill a section.

```markdown
# Analysis map

## Research question
[The question and estimand as the student states them, or as the code and documents suggest them, marked as such. Unknown if neither.]

## Data
- Files: [path, format, size; one line each]
- Unit of observation: [what one row is]
- n: [rows; units such as participants or sites; per condition if relevant]
- Key variables: [outcome(s), predictor(s) of interest, covariates, identifiers, with types]

## Pipeline
[Scripts and notebooks in run order, one line each on what they do.]
Choices found in code, not yet discussed:
- [file:line: the choice, e.g. drops rows with RT < 200 ms]

## Outputs
[Result files and figures, with the script that produces each, listed by name; reading a results file is outcome data and waits for a plan or the student's request.]
Results already seen by the student: [yes / no / unknown, from the student]

## Unknowns
- [what is not yet known, and what would settle it]
```

Update the map when something is verified: a data inspection, a confirmed plan
(recorded as planned, not as done, together with the student's prediction for it
in their words and its date), a run (recorded as done), the student
correcting a fact. When a choice found in code is discussed and logged in
`decisions.md`, replace its line with a reference to the entry, for example
`see D-004`.

## decisions.md

The student's research record: one entry per analytic decision. It is the
closest thing they have to a preregistration trail and the source for their
methods section, so it is append-only. Never edit or delete an entry. A
correction, a reversal, or a deviation from the confirmed plan is a new entry
that names the one it changes. Nothing in the grill skill deletes this file.

```markdown
# Decision log

Append-only record of analytic decisions for this project. Corrections and deviations are new entries.
```

Each entry, appended at the end:

```markdown
### D-001 [Short title]
- Date: YYYY-MM-DD
- Stage: [design / cleaning / model / inference / interpretation]
- Decision: [what was decided, specific enough to reproduce: the rule, threshold, model formula, or claim]
- Proposed by: [student / AI, accepted by student / AI, during pause (not reviewed by student)]
- Rationale: [the student's reason in their own words, quoted or closely paraphrased; "None given" if they gave none]
- Timing: [before seeing outcome data / after seeing outcome data / not known (made before this log began)]
- Status: [confirmatory / exploratory]
- Alternatives considered: [only those actually discussed; "None discussed" otherwise]
- Concern raised: [the concern, if you disagreed and the student went ahead; otherwise "None"]
- Changes: [D-nnn, if this entry deviates from or supersedes an earlier one; otherwise omit]
```

Numbering continues from the highest existing `D-` number, three digits, never
reused.

When to append:

- On **Confirm plan**: one entry per consequential decision in the confirmed
  plan. The prediction is not an analytic decision and gets no entry here; it
  is kept with the plan in `analysis-map.md`. Proposed additions that are inconsequential (file names, library) are
  not logged here.
- When the student deviates from a confirmed plan, after confirming the change.
- When the student settles on an interpretation of a result (stage
  `interpretation`).
- When the student goes ahead over a concern you raised: the entry for that
  decision carries the concern.
- When a decision is made while grilling is paused, for a student who
  completed onboarding and then paused: `Proposed by` is `student` or
  `AI, during pause (not reviewed by student)`, whichever is true. A profile
  that is paused with onboarding incomplete belongs to a student who has only
  used defend; nothing is logged for them.
- When an existing project's choice found in code is discussed with the student.
  If the student cannot say whether it was made before or after seeing outcome
  data, write `Timing: not known (made before this log began)`.

Timing is about the outcome data, not about the plan: a decision made after the
student saw any summary, test or plot of the outcome is `after seeing outcome
data`, even if it was made in good faith. A decision made after seeing outcome
data is `exploratory`. A decision made before is `confirmatory` when it is part
of the plan for testing the main question, and `exploratory` when the student
labels the analysis as exploratory from the start.

Rationale is the student's. If they adopted your proposal, the rationale is what
they said about why they accept it. Do not write your reasons into this field;
if your reasoning matters, it belongs in the conversation, not in their record.
