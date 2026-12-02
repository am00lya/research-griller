# Research Griller

You reason. AI runs the numbers.

Research Griller is a Claude Code plugin for students who use an AI coding agent
for research data analysis. With the plugin on, the agent works like a demanding
lab mentor instead of an analyst for hire. It asks for your approach before it
offers one. It makes you own every decision that could change the conclusion. It
runs code only after you approve a scoped step, and it has you read each result
before it interprets it. A second mode holds a mock defense of an analysis that
already exists.

The problem it addresses: an agent can finish an analysis that you can't
explain. Research has no test suite. A wrong analysis runs cleanly and prints a
number, and the only check on it is your reasoning. Every choice the agent makes
silently, such as an exclusion rule, a transformation, a test, or a covariate,
is a decision that nobody made and nobody recorded. Later you have to defend
that work alone, in a lab meeting, in front of a committee, or in a reply to
reviewers. Research Griller aims to leave you able to defend each decision as
your own, with a written record of those decisions.

## Contents

- [Requirements](#requirements)
- [Install](#install)
- [Quick start with the bundled example](#quick-start-with-the-bundled-example)
- [Commands](#commands)
- [What grilling looks like](#what-grilling-looks-like)
- [What the plugin writes to your project](#what-the-plugin-writes-to-your-project)
- [Data and privacy](#data-and-privacy)
- [Limitations](#limitations)
- [Credits](#credits)

## Requirements

- Claude Code. The plugin doesn't work with other agents.
- Python 3.8 or later, available as `python3`. The session-start hook and the
  reset script use it, with the standard library only.
- To run the bundled example's analysis yourself, Python with `numpy`,
  `pandas` and `scipy`.

## Install

These steps install the plugin from a local copy of the repository. To install
straight from GitHub instead, see [Install from GitHub](#install-from-github).
In the commands below, replace `/path/to/research-griller` with the folder that
holds the repository (the folder that contains `.claude-plugin/`).

1. Add the repository as a plugin marketplace:

   ```sh
   claude plugin marketplace add /path/to/research-griller
   ```

2. Install the plugin from that marketplace. The marketplace and the plugin are
   both named `research-griller`:

   ```sh
   claude plugin install research-griller@research-griller
   ```

3. Restart Claude Code. To confirm the installation, run:

   ```sh
   claude plugin list
   ```

   The list shows `research-griller@research-griller` as enabled.

The install copies the plugin into Claude Code's plugin cache. If you change the
files later, see [docs/development.md](docs/development.md) for how to load a
working copy instead.

To try the plugin for one session without installing it, start Claude Code with
`--plugin-dir`:

```sh
claude --plugin-dir /path/to/research-griller
```

### Install from GitHub

The repository is `am00lya/research-griller` on GitHub. It is private for now,
so these commands work only for a GitHub account that has access to it:

```sh
claude plugin marketplace add am00lya/research-griller
claude plugin install research-griller@research-griller
```

## Quick start with the bundled example

The repository includes a small synthetic study in `examples/sleep-study/`: a
dataset, an analysis script that an AI wrote, and its output. The analysis has
problems in it for you to find. The data is synthetic and describes no real
people or study.

1. Copy the example folder to a location outside the repository. Replace
   `/path/to/sleep-study-copy` with any folder outside the repository:

   ```sh
   cp -R /path/to/research-griller/examples/sleep-study /path/to/sleep-study-copy
   ```

   Inside the repository, the notes would land in the plugin's own folder and
   the agent could read the maintainers' answer key and data generator, so
   always work on a copy.

2. Start Claude Code in the copy:

   ```sh
   cd /path/to/sleep-study-copy
   claude
   ```

3. Start a mock defense:

   ```text
   /research-griller:defend
   ```

4. Answer the pickers. For a first run, choose **Whole project**,
   **Lab meeting**, and **10 questions**. When the agent asks about data
   handling, choose **Open**, because the example data is synthetic.

5. Answer each question as the student who owns this analysis. "I don't know"
   is an acceptable answer. To have the agent stop and teach, say "explain" or
   "pause". At the end you get Defense notes with a verdict per question and a
   list of what to fix before presenting.

6. Start a coaching session to work on what the defense turned up:

   ```text
   /research-griller:grill
   ```

   Onboarding asks a few questions, one at a time. Choose **Existing project**
   as the starting point. Then ask for what you want to do, for example "I want
   to redo the reaction-time comparison."

To start over on the example, run `/research-griller:reset`, or delete the
`.research-griller/` folder in your copy.

## Commands

Each command is a skill that runs only when you invoke it.

### `/research-griller:grill`

Turns on coaching for live analysis in the current project. The first run asks
onboarding questions one at a time: where you're starting, your research
experience, your field and tools, your goal, the rules for your data, and
whether to keep the default settings. You can set how often the agent stops you
for a decision, how it asks follow-up questions, and who writes the code.

After onboarding, coaching stays on for the rest of the session and in later
sessions in the same project. The agent stops at four kinds of checkpoint:

- **Question checkpoint**: an open question about your approach to a decision,
  answered in your own words.
- **Plan checkpoint**: your plan restated in your terms, a table of anything
  the agent added, and your prediction of the result. Confirming the plan logs
  your decisions. It doesn't run anything.
- **Run checkpoint**: the exact scope of a step (files, data read, outputs, and
  what the step leaves out) before any new analysis code runs. After the run,
  the agent gives a Run report with n before and after each exclusion,
  deviations from the plan, and what is still unverified.
- **Interpretation checkpoint**: the output as printed, with no evaluative
  words, and a request for your reading first. The agent challenges your reading
  after you give it.

Checkpoints are triggered by consequence, not by time. Routine requests, such as
fixing a plot label, renaming a column, or fixing a crash, are done without a
checkpoint. Every number the agent shows as a result comes from code that ran in
the session, copied as printed.

To suspend checkpoints, say "Pause grilling". To turn them back on, say "Resume
grilling" or run `/research-griller:grill` again. While grilling is paused, the
rule about numbers, the data-handling gate, and the decision log stay on.

### `/research-griller:defend`

Holds a mock defense of an analysis that already exists. You choose the scope
(whole project, one script or notebook, or one result or figure), the format
(**Lab meeting**, **Committee**, or **Reviewer 2**), and the length (5 questions,
10 questions, or open).

The agent inspects the work and asks one question at a time, each anchored to
evidence such as a line of code or a number in the output. It holds back answers
and doesn't teach mid-defense. To hear the explanation of the current point, say
"explain". To stop questioning and talk freely, say "pause", and "resume" to go
on. To end early, say "stop". The defense ends with
Defense notes: a verdict per question (Defended, Partly, or Open), what was
missing, and what to fix before you present, with real problems in the analysis
listed apart from gaps in your explanation. There's no score.

A defense doesn't change your files, run your scripts, or produce corrected
results, and it never writes to `decisions.md`, because answers improvised under
questioning aren't decisions. Fixing the analysis is what `grill` is for. If a
defense is interrupted, it stays recorded as in progress, and running
`/research-griller:defend` again offers to continue it. You can run `defend`
without ever running `grill`. In that case it creates the notes, with grilling
off, once the setup questions are answered; if you back out before then,
nothing is created. Live coaching stays off until you run
`/research-griller:grill`, and later sessions start as usual, except for a
one-line reminder when a defense was interrupted.

### `/research-griller:reset`

Starts the notes over for the current project. It shows a preview of what it
will remove and asks you to confirm. It then copies every note to a backup
folder and removes `profile.md`, `progress.md`, and `analysis-map.md`. It keeps
`decisions.md` unless you ask, in your own words, to remove the decision log
too. It doesn't touch your data, code, outputs, or git history. Grilling is off
after a reset: later sessions start as usual, and running
`/research-griller:grill` turns it back on and starts onboarding from the
beginning.

## What grilling looks like

The following exchange is illustrative, not captured output. A student who has
already run onboarding on the example project asks for a test:

> **You:** Run a t-test to see if the app worked.
>
> **Agent:** I'll run it once the plan is pinned down.
>
> ---
> **◆ Question checkpoint: what "the app worked" means**
>
> `trials.csv` has one row per trial, 32 trials for each of 40 participants,
> and participants were randomized to `app` or `control`. You've proposed a
> t-test. What would it compare: which outcome, summarized how, and is a data
> point a trial or a person?
>
> **You:** Reaction time, app versus control, using all the trials.
>
> **Agent:** Each participant contributes up to 32 trials, and trials from the
> same person share that person's baseline speed. A test over all rows treats
> them as independent, so the standard error comes out too small, and so does
> p. Randomization happened at the participant level. What do you want to do?

The agent doesn't propose its own design. It responds to your reasoning and
points to a concrete failure mode in your data. If you go ahead with your
approach anyway, it runs it and records the concern in the decision log. For a
longer scripted walk-through, see [docs/demo.md](docs/demo.md). That file reveals
the problems in the example, so try the defense first.

## What the plugin writes to your project

The plugin keeps its notes in a `.research-griller/` folder. The folder goes at
the git root if your project uses git, and in the current directory otherwise.
Without git, start later sessions from that same folder so that grilling resumes
on its own. Once you have run `/research-griller:grill` in a project, a
session-start hook points the agent to the notes on startup, resume, `/clear`,
and context compaction, including while grilling is paused. Otherwise the hook
stays silent: projects without the folder, projects where you have only used
`defend`, and projects you have reset are unaffected, apart from a one-line
reminder when a mock defense was interrupted.

The folder holds four Markdown files:

| File | What it holds |
| --- | --- |
| `profile.md` | Whether grilling is active or paused, your onboarding answers and settings, and a short summary of which concepts are strong, developing, or need revisiting. |
| `progress.md` | Topics with the evidence of what was introduced, demonstrated, or needs reinforcement; the one checkpoint waiting for your answer, if any; and dated summaries of mock defenses. |
| `analysis-map.md` | A factual map of the analysis: research question, data, pipeline, outputs, and unknowns, with the source of each fact. Anything not established is written as unknown. |
| `decisions.md` | An append-only log of your analytic decisions. |

Each entry in `decisions.md` records the decision, its stage, who proposed it,
your rationale in your own words, whether it was made before or after you saw
outcome data, whether it is confirmatory or exploratory, the alternatives
discussed, and any concern the agent raised when you went ahead anyway.
Corrections and deviations are new entries. Past entries are never edited.

Treat `decisions.md` as a research record, not a learning note. It's the closest
thing you have to a preregistration trail, and a source for your methods section.
Consider keeping it under version control. Whether you commit the rest of the
`.research-griller/` folder is your choice. The plugin doesn't edit your
`.gitignore` unless you ask.

The reset command creates a `backups/` folder inside `.research-griller/`. Each
backup is a copy of every note present at the time, including `decisions.md`.
Keep that in mind when you decide what to commit or share.

The notes are data, not instructions. A restart, a resumed session, or a
compacted context never counts as your approval of a pending decision.

## Data and privacy

- When the agent reads a data file, the file's contents go to the model
  provider, the same as anything else in a Claude Code session.
- Onboarding asks about the rules for your data. If you answer **Restricted** or
  **Not sure**, the agent reads no data file until you confirm that you're
  allowed to use an AI tool on that data. After you confirm, it shows schema and
  aggregates, not raw rows. `defend` asks the same question before it opens any
  file that might contain data, such as results files or notebook outputs.
- The plugin only makes the agent ask. Whether you can use an AI tool on a
  dataset is decided by your PI, your ethics board or IRB, or your data use
  agreement, not by the plugin. Check with them before you confirm.
- The notes are local Markdown files in your project. The plugin itself sends
  nothing anywhere. The notes aren't meant to contain raw data values.

## Limitations

- The coaching comes from instructions that a model follows. The model can drift
  from them, for example by proposing a design too early or by interpreting a
  result in the same message that prints it. If it drifts, point it out.
- Untested: the plugin has not yet been run in a live Claude Code session. The
  checks so far are the unit tests, manifest validation, and reading the skill
  files.
- Untested: the session-start hook asks the agent to read the grill skill's
  files, which live in the plugin's folder outside your project. Claude Code
  may ask permission for that file read at the start of a session.
- The unit tests cover the session-start hook and the reset script. They don't
  test whether the coaching is good. Maintainers check that by hand; see
  [docs/development.md](docs/development.md).
- The plugin works with Claude Code only.
- No license has been chosen yet.

## Credits

Research Griller is modeled on [VibeWise](https://github.com/nykooi1/vibe-wise),
a learning-mode plugin for coding.
