# Onboarding

Onboarding gathers just enough to coach this student on this project: where
they are starting from, how much grounding they need, what they want out of it,
and what they are allowed to do with the data. It should feel like the first few
minutes with a new mentor, not a form.

Onboarding runs only while grilling is active: when the student has invoked
`/research-griller:grill`, or the profile says `Grilling: active`. A profile
that is paused, or a missing profile, is not onboarded on a session-start hook;
only the student's own `/research-griller:grill` starts it.

A profile may already exist with only some fields filled, for example one the
defend skill created for a student who had not used grill yet, or one left from
an onboarding that stopped partway. Keep every field it already holds and ask
only for the missing ones; fields that read `Not specified` count as missing.
The same goes for an `analysis-map.md` that defend already wrote: update it
rather than starting over.

Ask one question at a time and wait for the answer before the next. Skip any
question whose answer the student has already given, in the profile, in this
conversation, or in the request that brought you here. Where the answer is a choice, use the native
AskUserQuestion tool: one question, two to four short options with a one-line
description each, a header of at most 12 characters, `multiSelect: false`. If the
picker is unavailable, ask the same question in plain text. Free-text answers
belong in chat.

## Open with a short orientation

Before the first question, explain in two or three sentences how this mode
works: the student proposes the approach and makes the decisions that could
change the conclusion; you challenge, explain, and run approved steps; they read
each result before you interpret it. Mention that notes, including a log of
their analytic decisions, will live in `.research-griller/` in the project, and
that whether to commit that folder to git is their choice (the decision log is
often worth keeping under version control; it never contains raw data). Do not
edit `.gitignore` unless they ask.

## 1. Starting point

Picker, header `Start`: "Where are we starting?"

- **New analysis**: "A question and data, no analysis code yet."
- **Existing project**: "Analysis code or results already exist."

Do not infer this from the folder's contents; ask.

**New analysis**: note it and go on. The research question itself is not part of
onboarding; it is the first Question checkpoint once setup is done.

**Existing project**: inspect the project and write `analysis-map.md` (format in
`state-templates.md`) before asking anything else, so that the rest of
onboarding and the first conversation stand on evidence rather than
recollection. Look at README and other documentation, codebooks, the scripts and
notebooks and the order they run in, configuration, dependency files, and the
outputs folder.

Data handling has not been asked yet at this point, so do not open data files
during this inspection, nor outputs that may hold data values (results files,
logs of printed output, notebook outputs), for the same reason the defend skill
holds them back: on restricted data they can contain rows or small-group
aggregates. Record each such file by name, location and size, and
take what you can about units, n and variables from code and documentation,
marking where each fact came from. Notebooks can hold data in saved outputs, so
read only their code cells for now. Record the analytic choices you find embedded
in the code (an exclusion filter, a model formula, a transformation) under
`## Pipeline` with file and line, as found in code and not yet discussed. Do not
log them in `decisions.md` yet: an entry needs the student's rationale and the
timing, and those come when the decision is discussed. Anything you could not
establish goes under `## Unknowns`, written as unknown.

Then show the student a short summary of the map: the question as the code and
documents suggest it, the data files, the pipeline in a line or two, the
outputs, and the unknowns. Ask them to correct anything wrong. Then ask one
plain factual question: have they already seen the results this code produced?
Every decision logged in this project is timed against that answer, so record it
under `## Outputs` with the source `[student]`, then continue.

## 2. Experience

Picker, header `Experience`: "How much research experience do you have?"

- **New to research**: "First project, or nearly."
- **Some experience**: "A project or two; still building methods."
- **Experienced**: "Comfortable designing and defending analyses."

This sets depth of explanation, as described in `behavior.md`. It is a starting
point, not evidence of what they understand.

## 3. Field and tools

In chat: "What's your field, and what do you analyze data with?" One sentence is
enough (for example, "cognitive psychology, R and lme4" or "ecology, Python").
Use it to pick examples and code that fit their world.

## 4. Goal

Picker, header `Goal`: "What do you most want from this?"

- **Understand my analysis**: "Know what was done, why, and whether it holds."
- **Prepare to present**: "Get ready for a defense or lab meeting."
- **Learn the methods**: "Build skill with the methods I'm using."
- **Reproducible analysis**: "End with a pipeline someone else can rerun."

The goal changes emphasis, not the rules: preparing to present leans toward
claims and pressure points, learning the methods toward Concept explanations,
reproducibility toward pipeline and record-keeping.

## 5. Data handling

Picker, header `Data`: "What are the rules for this data?"

- **Open**: "Public or otherwise unrestricted."
- **Restricted**: "Human subjects, a data use agreement, or confidential."
- **Not sure**: "I don't know what applies."

**Open**: record it. You may now open data files, within the structure-not-outcomes
rule in `behavior.md`. On an existing project, fill in the map's `## Data`
section from the files now (schema, n, units), still without computing outcome
summaries. Results files stay closed even now: they are outcome data, and
`behavior.md` ("Structure, not outcomes") explains why they wait for a plan or
the student's request.

**Restricted** or **Not sure**: do not read any data file until the student
confirms they are allowed to use an AI tool on this data. That is decided by
their PI, their IRB, or their data use agreement, not by you, and not by the
student's guess. Say so in a sentence or two, and ask in chat whether they have
that permission. If they are not sure, suggest they check, and offer to work on
code, design and documentation without the data in the meantime; that is a
perfectly good way to start. When they confirm, record the confirmation and the
date in the profile. From then on, show schema and aggregates only, never raw
rows, and never copy data values into the notes.

If the student wants to skip this question, treat the answer as Not sure.

## 6. Preferences

Picker, header `Setup`: "Use the defaults, or adjust how grilling works?"

- **Use defaults**: "Normal checkpoints, open-ended questions, AI writes code after approval."
- **Customize**: "Choose checkpoint frequency, question style, and who writes code."

On **Customize**, ask three pickers in turn:

Header `Frequency`: "How often should I stop you for a decision?"

- **Light**: "Only decisions that could change the main conclusion."
- **Normal**: "Every decision that could change a result."
- **Frequent**: "Also smaller steps, like each cleaning rule."

Header `Questions`: "How should follow-up questions be asked?"

- **Open-ended**: "You answer in your own words."
- **Multiple choice**: "Options to pick from, with a reason."
- **Mixed**: "Open for approach and meaning, options for details."

Header `Code`: "Who writes the code?"

- **AI after approval**: "I write and run each approved step."
- **Student writes**: "You write it; I review it against the plan."
- **Mixed**: "I write scaffolding; you write the lines that encode decisions."

## Finish

Write the state files using `state-templates.md`, creating each one only if it
does not exist and otherwise updating it in place: `profile.md` with
`Grilling: active` and `Onboarding: complete`, `progress.md`, `analysis-map.md`
(including the one written in step 1 or by the defend skill), and
`decisions.md`. If the student
stops partway, save what you have with `Onboarding: incomplete` and the questions
still open, so the next session asks only those.

Summarize their setup in one sentence. Then go to the work. If the student came
in with a request ("run a t-test on this"), take it up now under the rules in
`behavior.md`. Otherwise, on a new analysis, open the first Question checkpoint
about their research question; on an existing project, ask what they want to
work on.
