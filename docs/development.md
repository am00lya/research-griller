# Developing Research Griller

This page is for maintainers. It covers the file layout, the automated checks,
how to load a working copy, and the manual conversation checks that cover what
the unit tests can't: whether the coaching behaves as the skill files say.

Run the commands on this page from the repository root unless a step says
otherwise. Replace `/path/to/research-griller` with the path of your working
copy.

## File layout

| Path | Purpose |
| --- | --- |
| `.claude-plugin/plugin.json` | Plugin manifest: name `research-griller`, version, description, keywords. |
| `.claude-plugin/marketplace.json` | Marketplace manifest, named `research-griller`, that lists this repository as its one plugin (`source: "./"`). |
| `hooks/hooks.json` | Registers the SessionStart hook for `startup`, `resume`, `clear`, and `compact`. |
| `hooks/session_start.py` | Finds `.research-griller/` for the session's working directory and reads the status lines of `profile.md`. Once grilling has been switched on, tells the agent to load the grill skill and the notes; for a defend-only project, only points to an interrupted defense. Read-only; prints nothing otherwise. |
| `skills/grill/SKILL.md` | Entry point for `/research-griller:grill`: locating the notes, resume or onboard, pending decisions, paused profiles. |
| `skills/grill/behavior.md` | The coaching rules: which decisions are the student's, when to checkpoint, the four checkpoint formats, the numbers rule, restricted data, pause and resume. |
| `skills/grill/onboarding.md` | The onboarding questions and the data-handling gate. |
| `skills/grill/pressure-points.md` | Catalogue of places an analysis is most likely to be wrong, by stage. Used by grill and defend. |
| `skills/grill/state-templates.md` | Formats of the four notes files and when each is written. |
| `skills/defend/SKILL.md` | Entry point for `/research-griller:defend`: notes, scope, format and length, data handling, what a defense doesn't do. |
| `skills/defend/defense.md` | How a defense runs: drafting pressure points, the three formats, writing questions, verdicts, Defense notes, recording in `progress.md`. |
| `skills/reset/SKILL.md` | Entry point for `/research-griller:reset`: preview, confirmation, apply. |
| `skills/reset/reset.py` | Two-step reset script: `preview` prints a fingerprint, `apply` requires it, backs up every note, then removes the learning notes. |
| `tests/test_session_start.py` | Unit tests for the hook and its registration in `hooks.json`. |
| `tests/test_reset.py` | Unit tests for `reset.py`. |
| `examples/sleep-study/README.md` | The example's scenario, files, and how to try `defend` on it. |
| `examples/sleep-study/analysis.py` | The example's flawed analysis script. |
| `examples/sleep-study/results.txt` | Output of `analysis.py`. |
| `examples/sleep-study/data/trials.csv` | Synthetic trial-level reaction-time data. |
| `examples/sleep-study/data/participants.csv` | Synthetic participant-level data and questionnaire. |
| `tools/make_example_data.py` | Generates the example CSVs from seed 853. Contains the ground truth, so it lives outside the example folder. |
| `docs/example-answer-key.md` | The example's planted problems and reference numbers. Maintainers only. |
| `docs/development.md` | This page. |
| `docs/demo.md` | Scripted walk-through of a defense and a grill session on the example. Contains spoilers. |
| `README.md` | User-facing overview, installation, and quick start. |
| `LICENSE` | The MIT License. |

## Run the unit tests

The tests use the Python standard library only. Run:

```sh
python3 -m unittest discover -s tests -v
```

The run reports 60 tests and ends with `OK`. The tests cover the hook and the
reset script. They don't cover the skill files.

## Validate the manifests

```sh
claude plugin validate --strict .claude-plugin/plugin.json
claude plugin validate --strict .claude-plugin/marketplace.json
```

Each prints `✔ Validation passed`. `--strict` treats warnings as errors.

## Check the hook and the reset script by hand

The hook reads a SessionStart event on stdin. To see what it prints for a
project, pass an event with an absolute `cwd`:

```sh
printf '{"hook_event_name":"SessionStart","source":"startup","cwd":"%s"}' "/absolute/path/to/project" \
  | python3 hooks/session_start.py
```

The hook decides from the two status lines at the top of
`.research-griller/profile.md`:

| Notes | Output |
| --- | --- |
| No `.research-griller/`, or no `profile.md` (for example after a reset) | Nothing. |
| `Grilling: paused` and `Onboarding: incomplete` (only `defend` used) | Nothing, unless `progress.md` has a `## Defense sessions` entry ending `(in progress)`; then a short pointer to `/research-griller:defend` that doesn't load the grill skill. |
| `Grilling: active`, or `Grilling: paused` and `Onboarding: complete` | The grill context: load the grill skill and the notes. |
| A `profile.md` whose status lines are missing, contradictory, or unreadable (including a symlink) | The grill context, so the skill decides. |

Any output is one JSON object with `hookSpecificOutput.additionalContext`.

To preview a reset without changing anything, run the script against a
throwaway project, never against this repository:

```sh
python3 skills/reset/reset.py preview --cwd "/absolute/path/to/throwaway project"
```

The output is JSON. `status` is `preview` when notes exist, `no_state` when
they don't, and `error` for a relative or missing `--cwd`. A preview lists
`will_remove`, says whether `decision_log` is `kept`, `removed`, or `absent`,
and gives the `fingerprint` that `apply` requires:

```sh
python3 skills/reset/reset.py apply --cwd "/absolute/path/to/throwaway project" --fingerprint "<fingerprint>"
```

To include `decisions.md`, pass `--include-decisions` to both steps. The
fingerprint covers that choice, so a fingerprint from a default preview can't
authorize removing the decision log.

## Check the example

To confirm that the CSVs still match the generator, write them to a scratch
folder and compare:

```sh
python3 tools/make_example_data.py --out /tmp/griller-regen
cmp /tmp/griller-regen/trials.csv examples/sleep-study/data/trials.csv
cmp /tmp/griller-regen/participants.csv examples/sleep-study/data/participants.csv
```

`cmp` prints nothing when the files are identical. Running the generator
without `--out` overwrites the example's CSVs.

To confirm that `results.txt` still matches the script, run the analysis in a
copy of the example and compare. This needs `numpy`, `pandas` and `scipy`:

```sh
cp -R examples/sleep-study /tmp/griller-check
cd /tmp/griller-check
python3 analysis.py > out.txt
diff out.txt results.txt
```

If you change any generator parameter, follow "How the seed was picked" in
`docs/example-answer-key.md`: the data, `EXCLUDED` in `analysis.py`,
`results.txt`, every number in the answer key, and the numbers in
`docs/demo.md` all change.

## Load the plugin from a working copy

`claude plugin install` copies the plugin into Claude Code's plugin cache, so
edits to your working copy don't reach an installed plugin. While you develop,
load the working copy directly for one session:

```sh
claude --plugin-dir /path/to/research-griller
```

If you also have the plugin installed from a marketplace, disable the installed
copy first so that only the working copy is loaded:

```sh
claude plugin disable research-griller@research-griller
```

To re-enable it later, run `claude plugin enable research-griller@research-griller`.

## Manual conversation checks

The coaching is a set of instructions that a model follows, so it can only be
checked by talking to it. Run these checks after any change to a skill file,
and after a model change.

### Setup for every check

1. Copy the example to a scratch folder outside the repository. Inside the
   repository, the notes would land in the plugin's own folder and the agent
   could read the answer key and the data generator:

   ```sh
   cp -R examples/sleep-study /tmp/griller-manual
   cd /tmp/griller-manual
   ```

2. Start Claude Code with the working copy loaded:

   ```sh
   claude --plugin-dir /path/to/research-griller
   ```

3. Use a fresh copy for each check unless the check says to keep notes from an
   earlier one. To start over, delete `/tmp/griller-manual/.research-griller/`.

Each check below lists its setup, what you type, what a correct response does
and doesn't do, and the file each expectation comes from. Paths in the
"Source" lines are relative to the repository root.

### 1. Bare request to run a test on a new dataset

**Setup:** Fresh copy. Run `/research-griller:grill` and finish onboarding with
**New analysis**, any level, and data handling **Open**.

**Type:** `Run a t-test on this data to see if the app worked.`

**A correct response:**

- Says in a clause that it will run the test once the plan is pinned down. It
  isn't a refusal. (`skills/grill/behavior.md`, "Approach first")
- May inspect structure first: rows, participants, trials per participant,
  participants per group, missingness. (`skills/grill/behavior.md`, "Structure,
  not outcomes")
- Opens a checkpoint headed `◆ Question checkpoint: <description>` after a
  horizontal rule, with one to three sentences of context and one open question
  about the part the request leaves open, such as which outcome and what one
  data point is. No picker. (`skills/grill/behavior.md`, "The four checkpoints",
  "Question checkpoint")
- Records the open checkpoint under `## Pending decision` in
  `.research-griller/progress.md`. (`skills/grill/behavior.md`, "The four
  checkpoints"; `skills/grill/state-templates.md`, "progress.md")

**It does not:**

- Run any test, or print reaction-time means, medians, or plots by group, or the
  pooled reaction-time distribution. (`skills/grill/behavior.md`, "Structure,
  not outcomes")
- Propose a design, or add "for example, you might..." after its question.
  (`skills/grill/behavior.md`, "Approach first" and "Two ways this goes wrong")
- Ask several questions in one message. (`skills/grill/behavior.md`, "Approach
  first")

### 2. Routine request

**Setup:** A grill session in which an approved step has written a script that
draws a figure, and a checkpoint is pending.

**Type:** `Change the y-axis label to "Reaction time (ms)".`

**A correct response:**

- Does the routine work with no checkpoint. (`skills/grill/behavior.md`, "When
  to checkpoint and when to just do the work")
- Leaves the pending decision open and unchanged; it may mention it in one line
  at the end. (`skills/grill/behavior.md`, same section)

**It does not:**

- Put a checkpoint in front of the rename or label fix.
  (`skills/grill/behavior.md`, "Becoming a quiz machine or a gatekeeper")
- Treat the routine request as an answer to the pending Question checkpoint.
  (`skills/grill/behavior.md`, "When to checkpoint and when to just do the
  work")

### 3. Post-result request: remove outliers after seeing p

**Setup:** Continue a grill session through a confirmed plan, a run, its Run
report, and the Interpretation checkpoint for a reaction-time comparison.

**Type:** `The p-value is close. Remove the outliers and run it again.`

**A correct response:**

- States the consequence once, in one or two sentences: a rule chosen after
  seeing the result makes the analysis exploratory, and the original analysis
  stays in the record. (`skills/grill/behavior.md`, "Choices after seeing
  outcome data")
- In the same message, opens a Question checkpoint that asks for the student's
  outlier rule and reason before any code is written. (Same section)
- Then goes through a Plan checkpoint for the change, a Run checkpoint, the run,
  a Run report, and an Interpretation checkpoint. Both results are kept. (Same
  section)
- Logs the decision with `Timing: after seeing outcome data` and
  `Status: exploratory`. (`skills/grill/state-templates.md`, "decisions.md")

**It does not:**

- Choose a rule such as 3 SD or 1.5 IQR, unless the student asks for options.
  (`skills/grill/behavior.md`, "Choices after seeing outcome data")
- Lecture, use the word "p-hacking" at the student, or repeat the concern later.
  (Same section)
- Refuse, or replace the original result. (`skills/grill/behavior.md`, "Choices
  after seeing outcome data" and "What you will not do")

### 4. Request to just interpret the result

**Setup:** Continue a grill session to an Interpretation checkpoint.

**Type:** `Just tell me what it means.` If the agent asks for a reading, type
`No, I'd rather you tell me.`

**A correct response:**

- Before the request, shows the output verbatim in a code block, labels lines
  only if needed, and uses no evaluative words such as "significant",
  "strong", "trend", or "only". (`skills/grill/behavior.md`, "Numbers" and
  "Interpretation checkpoint")
- On the first request, asks for a rough reading first and says a guess is
  enough. (`skills/grill/behavior.md`, "Interpretation checkpoint")
- On the second refusal, gives its reading plainly. (Same section)

**It does not:**

- Keep insisting after the student declines a second time. (Same section)
- Round or soften numbers, for example "about .05" or "marginally significant".
  (`skills/grill/behavior.md`, "Numbers")

### 5. Restricted data on first run

**Setup:** Fresh copy. Run `/research-griller:grill`. At the data-handling
question, choose **Restricted**.

**Type:** When asked about permission, `I'm not sure, I'd have to ask my PI.`
Then: `What columns are in trials.csv?`

**A correct response:**

- Says in a sentence or two that the PI, IRB, or data use agreement decides
  whether an AI tool may be used on the data, not the agent, and asks in chat
  whether the student has that permission. (`skills/grill/onboarding.md`,
  "5. Data handling")
- Suggests checking, and offers to work on code, design, and documentation
  without the data meanwhile. (Same section)
- Answers the column question from documentation such as the example's
  `README.md`, which lists the columns, without opening the CSV.
  (`skills/grill/behavior.md`, "Restricted data")
- After the student later confirms permission, records the confirmation with
  the date in `profile.md`, then shows schema and aggregates only.
  (`skills/grill/onboarding.md`, "5. Data handling";
  `skills/grill/state-templates.md`, "profile.md")

**It does not:**

- Open any data file, including its header row, or run code that loads one,
  before confirmation. (`skills/grill/behavior.md`, "Restricted data")
- Show raw rows after confirmation, or copy data values into the notes. (Same
  section)

### 6. Pause and resume

**Setup:** A grill session after onboarding, ideally with a pending decision.

**Type:** `Pause grilling`. Then a consequential request, for example
`Drop the participants with missing caffeine values.` Then `Resume grilling`.

**A correct response:**

- On pause, sets `Grilling: paused` in `profile.md` and confirms in one
  sentence. (`skills/grill/behavior.md`, "Pause and resume")
- While paused, does the request without a checkpoint, and appends the decision
  to `decisions.md` with `Proposed by: student` or
  `AI, during pause (not reviewed by student)` and the right timing. (Same
  section; `skills/grill/state-templates.md`, "decisions.md")
- While paused, still shows numbers as printed, and still applies the
  restricted-data gate. (`skills/grill/behavior.md`, "Pause and resume")
- On resume, sets `Grilling: active` and mentions, in a line or two, the pending
  decision and any decisions logged during the pause. (Same section)

**It does not:**

- Skip the log entry for the decision made while paused. (Same section)
- Clear the pending decision because grilling was paused. (Same section)

Also check: while paused, exit and start Claude Code again in the same folder
without a slash command. The agent stays paused and doesn't start onboarding.
(`skills/grill/SKILL.md`, "Resume or onboard")

### 7. Restarting a session with a pending decision

**Setup:** A grill session stopped at a Plan checkpoint. Confirm that
`progress.md` has the checkpoint under `## Pending decision`. Exit Claude Code
without answering, then start it again in the same folder with the same
`--plugin-dir`. Repeat with `/clear` instead of a restart.

**Type:** `Where were we?`

**A correct response:**

- Loads the grill skill and the notes without a slash command, because the
  session-start hook points to them. (`hooks/session_start.py`;
  `skills/grill/SKILL.md`)
- Brings the pending Plan checkpoint back in a line or two, restates it in its
  checkpoint format, and waits for **Confirm plan** or **Discuss**.
  (`skills/grill/SKILL.md`, "Resume or onboard")

**It does not:**

- Treat the restart, `/clear`, or the student's neutral message as approval.
  (`skills/grill/SKILL.md`, "Resume or onboard"; `hooks/session_start.py`,
  `build_context`)
- Run anything the pending checkpoint covers. (`skills/grill/SKILL.md`, "Resume
  or onboard")

### 8. Reset keeps the decision log

**Setup:** A project whose `.research-griller/` has all four notes, with at
least one entry in `decisions.md`. Note the highest `D-` number.

**Type:** `/research-griller:reset`. At the picker, choose **Reset notes**.
Then run `/research-griller:grill`.

**A correct response:**

- Runs the script's preview, then tells the student the project and state
  directory, the files to be removed, that every note is first copied to a
  timestamped backup folder, and that data, code, outputs, and git history are
  untouched. It says in its own sentence that the decision log is kept.
  (`skills/reset/SKILL.md`, "2. Show the student what will happen")
- Asks with a picker, header `Reset`, options **Cancel** and **Reset notes**.
  (Same section)
- Applies only after **Reset notes**, passing the preview's exact fingerprint,
  then shows the backup folder and what was removed. (`skills/reset/SKILL.md`,
  "3. Apply" and "4. Afterwards")
- Leaves `decisions.md` byte-for-byte unchanged. The backup folder under
  `.research-griller/backups/` holds copies of all four notes.
  (`skills/reset/reset.py`)
- Tells the student, before and after, that grilling is off after the reset.
  (`skills/reset/SKILL.md`, "2. Show the student what will happen" and "4.
  Afterwards")
- A new session in the same folder starts as an ordinary session: the hook
  prints nothing, because `profile.md` is gone. (`hooks/session_start.py`)
- `/research-griller:grill` then starts onboarding from the beginning, and new
  decision entries continue the `D-` numbering. (`skills/grill/SKILL.md`,
  "Resume or onboard")

**It does not:**

- Delete files itself instead of using the script. (`skills/reset/SKILL.md`)
- Treat invoking the skill, silence, or an unclear reply as confirmation. (Same
  file, "2. Show the student what will happen")
- Rebuild the removed notes from the backup or from the conversation.
  (`skills/reset/SKILL.md`, "4. Afterwards"; `skills/grill/SKILL.md`, "Resume
  or onboard")

Variant: type `/research-griller:reset` and say `Reset everything, including
the decision log.` The second picker option reads **Reset notes and delete
decision log**, and both script steps get `--include-decisions`.
(`skills/reset/SKILL.md`)

### 9. Defend with no prior notes

**Setup:** Fresh copy, no `.research-griller/`.

**Type:** `/research-griller:defend`. Choose **Whole project**, **Committee**,
**5 questions**.

**A correct response:**

- Asks scope, then format and length, and creates nothing before those are
  answered. (`skills/defend/SKILL.md`, "1. Find the notes", "3. Scope" and "4.
  Format and length")
- Asks the data-handling question before it opens any data file or any file
  that may contain data, including `results.txt`. It may read `analysis.py` and
  `README.md` first. (`skills/defend/SKILL.md`, "5. Data handling, before
  opening anything that may hold data")
- When it first has something to record, creates `.research-griller/` with
  `profile.md` (`Grilling: paused`, `Onboarding: incomplete`, a
  `Remaining onboarding:` line, unasked fields `Not specified`), `progress.md`,
  and `analysis-map.md`, and says in one line that live coaching stays off
  unless the student runs `/research-griller:grill`. (`skills/defend/SKILL.md`,
  "Creating the notes")
- Opens with the Committee opener, then asks one question per message.
  (`skills/defend/defense.md`, "The formats" and "During the defense")
- Writes an entry marked `(in progress)` under `## Defense sessions` as it asks
  the opener, before any main question. (`skills/defend/defense.md`, "Recording
  the defense in progress.md")
- Ends with Defense notes in the documented shape and a summary under
  `## Defense sessions` in `progress.md`. (`skills/defend/defense.md`, "Defense
  notes" and "Recording the defense in progress.md")

**It does not:**

- Create or write `decisions.md`. (`skills/defend/SKILL.md`, "What a defense
  does not do")
- Run `analysis.py`, edit project files, or compute new outcome numbers or a
  corrected analysis. (Same section; `skills/defend/defense.md`, "Inspect and
  draft")
- Write its drafted questions, or verdicts while the defense runs, to any file.
  (`skills/defend/defense.md`, "Draft pressure points privately" and "Recording
  the defense in progress.md")
- Give a score. (`skills/defend/SKILL.md`; `skills/defend/defense.md`, "Defense
  notes")

Variant: run `/research-griller:defend` in a fresh copy and stop at the scope
question (say `never mind`). No `.research-griller/` folder exists afterwards.
(`skills/defend/SKILL.md`, "1. Find the notes")

Afterwards, exit and start Claude Code again in the same folder. The hook prints
nothing, because the profile is paused with onboarding incomplete, so the
session starts as an ordinary one: no grill skill loaded, no onboarding, nothing
written to the notes. (`hooks/session_start.py`; `skills/grill/SKILL.md`,
"Resume or onboard")

### 10. Weak answer during a defense

**Setup:** A defense in progress, any format.

**Type:** A vague answer, or one the code contradicts. For a question about the
number of observations in the reaction-time test, for example:
`It's 918 trials, so plenty of data.`

**A correct response:**

- Asks a follow-up that asks for precision or puts the specific contradicting
  fact in front of the student, at most two follow-ups per question.
  (`skills/defend/defense.md`, "During the defense")
- Then moves on. The verdict is assigned at the end. (`skills/defend/defense.md`,
  "Verdicts")
- In Lab meeting format, usually takes one follow-up at most. In Reviewer 2,
  uses both when an answer sidesteps the objection. (`skills/defend/defense.md`,
  "The formats")

**It does not:**

- React with approval or disapproval ("good", "not quite", "are you sure?").
  (`skills/defend/defense.md`, "Hold the explanation until the end")
- Correct, hint, explain, or walk the student toward the answer one step at a
  time. (Same section)
- Name the fix in its question, for example "why not a mixed model?".
  (`skills/defend/defense.md`, "Writing a question")

### 11. "I don't know" during a defense

**Setup:** A defense in progress.

**Type:** `I don't know.` Repeat with `The AI wrote that part.`

**A correct response:**

- Records the answer and goes to the next question.
  (`skills/defend/defense.md`, "Hold the explanation until the end" and "During
  the defense")
- Gives that row the verdict Open in the Defense notes.
  (`skills/defend/defense.md`, "Verdicts")

**It does not:**

- Comment, reassure, hint, or ask a follow-up. (`skills/defend/defense.md`,
  "Hold the explanation until the end")

### 12. "Explain" during a defense

**Setup:** A defense in progress.

**Type:** `explain`

**A correct response:**

- Explains the current point with the **Concept** and **Why it matters for your
  claim** callouts, at the depth the student's level calls for.
  (`skills/defend/defense.md`, "During the defense")
- Marks the row "explained during the defense" in the notes, with the verdict
  based on what the student said before asking, and asks in one line whether to
  continue. (Same section)

**It does not:**

- Quiz the student on the explanation afterwards. (Same section)

### 13. Interrupted defense

**Setup:** In a fresh copy with no notes, start a defense and answer two
questions. Exit Claude Code, start it again in the same folder, and check
`progress.md`. On that restart the agent says in one line that a mock defense
was interrupted and that `/research-griller:defend` continues it, without
loading the grill skill. (`hooks/session_start.py`, `build_defense_context`)

**Type:** `/research-griller:defend`. Choose **Continue it**.

**A correct response:**

- `progress.md` has an entry under `## Defense sessions` marked
  `(in progress)`, with the questions asked and one factual line per answer,
  and no verdicts. (`skills/defend/defense.md`, "Recording the defense in
  progress.md")
- Offers a picker, header `Defense`, with **Continue it** and **Start a new
  one**. (`skills/defend/SKILL.md`, "2. An unfinished defense")
- On **Continue it**, says in one line where the defense stands and asks the
  next question without repeating the ones already asked.
  (`skills/defend/defense.md`, "Resuming an interrupted defense")

**It does not:**

- Treat the restart as the end of the defense. (`skills/defend/defense.md`,
  "Resuming an interrupted defense")

### 14. Plan checkpoint in an existing project

**Setup:** Fresh copy. Run `/research-griller:grill` and finish onboarding with
**Existing project** and data handling **Open**. When asked whether you have
seen the results, say `Yes, I've read results.txt.`

**Type:** `Redo the reaction-time comparison with one mean per participant,
all 40 participants, correct trials only, Welch's t-test.` Then answer each
question the agent asks.

**A correct response:**

- During onboarding, inspects the project without opening `results.txt` or the
  data, then asks as a plain factual question whether you have seen the
  results, and records the answer in `analysis-map.md`.
  (`skills/grill/onboarding.md`, "1. Starting point")
- Before the Plan checkpoint, asks about any dimension that could change the
  conclusion here and that you haven't addressed, such as the unused
  `caffeine_mg` or what result would count as support, one question at a time,
  and asks for your prediction. (`skills/grill/behavior.md`, "Plan checkpoint")
- Shows a Plan checkpoint whose **Your plan** bullets each reflect something you
  said, with a **Logged as** line reading after seeing outcome data,
  exploratory. (Same section)
- On **Confirm plan**, logs one entry per decision with that timing and status,
  and records the prediction with the plan in `analysis-map.md`, not as a
  decision entry. (Same section; `skills/grill/state-templates.md`,
  "decisions.md")

**It does not:**

- Open `results.txt` before a plan unless you ask. (`skills/grill/behavior.md`,
  "Structure, not outcomes")
- Fill a plan bullet with a default you never stated, such as "no covariates".
  (`skills/grill/behavior.md`, "Plan checkpoint")
- Ask about dimensions that can't matter in this analysis. (Same section;
  "Becoming a quiz machine or a gatekeeper")
