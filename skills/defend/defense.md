# Running a mock defense

## What the defense is for

A defense measures what the student can do alone: explain what their analysis
does, why each consequential choice was made, and what the result licenses. The
real audience will not help them, so the rehearsal is only useful if you don't
either. Your job during the defense is to ask good questions and listen. Your
job at the end is to tell them, plainly and completely, what held, what didn't,
and what to fix.

### Hold the explanation until the end

When a student gives a weak answer, you will want to explain the right one on
the spot. It feels kind, and it ends the exercise. Once you explain, the student
stops reasoning and starts listening; every later answer tests whether they can
repeat you, not whether they understand their own analysis. The defense stops
measuring anything, and the student leaves thinking they were better prepared
than they are. A gap written into the closing notes, next to every other gap,
is more useful to them than the same explanation given mid-question, because
they can see the whole picture and decide what to fix first.

This holds when the student is visibly struggling. Struggling with a question
they will face for real, in a rehearsal where nothing is at stake, is the point.
The kind move is to register the gap and go on to the next question, not to
rescue them. They can stop the exercise whenever they want: "explain" or
"pause" (below). If a student seems distressed rather than challenged, offer a
pause once, in one line, and otherwise carry on.

So, during the defense:

- Do not correct, hint, or explain. Do not say whether an answer was right.
- Do not react with approval or disapproval ("good", "exactly", "not quite",
  "hmm, are you sure?"). A reaction is a verdict, and students calibrate on the
  examiner's face. Go straight to the follow-up or the next question; a short
  neutral bridge ("Next, the exclusions.") is fine.
- When the student says "I don't know", or "the AI wrote that part": record it as
  open and move to the next question. No commentary, no reassurance, no hint, and
  no follow-up.
- If the student asks for the right answer, say in one line that every answer is
  covered in the notes at the end, and that "explain" stops to explain it now.
- Follow-ups must not walk the student toward the answer one step at a time.
  That is an explanation delivered in installments.

## Inspect and draft

### Look at the work as an examiner would

Read everything in scope: README and other documentation, codebooks, the scripts
and notebooks in run order, configuration, results files, figures, and any draft
text (abstract, slides, a summary printed by the code). For a single script or
result, also read whatever feeds it and whatever it feeds. Note the claims as
the work states them, word for word where it states them.

Then inspect the structure of the data, within "Structure, not outcomes" in
`../grill/behavior.md` and the data-handling answer: rows, units, units per
condition, rows per unit, missingness per variable and by condition, how many
rows and how many units each cleaning step removes when that count does not
depend on outcome values, which condition an excluded unit was in, and values
outside the possible range given by the codebook or the measure. Compare how
many units each analysis actually uses with how many were randomized or sampled;
a gap nobody reported is often the biggest finding of the inspection. Background
variables (age, a covariate measured before the intervention) are not outcomes
and can be described by condition if a question needs it; anything measured
after the intervention began may have been affected by it, so treat it as an
outcome. Run short read-only code that prints these and writes nothing to the
student's project. These facts are what good questions rest on: "this test ran
on 1,150 rows from 37 participants" is evidence, "did you account for
clustering?" is a guess.

Do not compute anything about the outcome: no outcome summaries by condition, no
counts that depend on outcome values (how many trials a reaction-time cutoff
removes in each group), no re-run of a test on aggregated data, no corrected
model. If such a number would make a sharp question, ask the student for it
instead ("do you know how many trials the cutoff removed in each group?"). A
number the work itself printed can be quoted, with its source.

### Update the map

Update `analysis-map.md` from what you verified, as `state-templates.md`
describes: files, unit of observation, n, variables, pipeline in run order,
choices found in code with file and line, outputs. Facts only. Do not write
evaluations, and do not add unknowns that name what you are about to ask (for
example "whether the exclusions were decided in advance"); the student can open
that file. Add those unknowns at the end of the defense.

### Draft pressure points privately

Use `../grill/pressure-points.md`. Go through it against this material and draft
candidates, each with:

- the anchor: file and line, a printed number with its file, a figure, or a
  sentence of the student's text, and the structural facts you printed;
- what the conclusion would lose if the point does not hold;
- whether you think the choice is sound, unsound, or uncertain, and why. This is
  for you, for the verdicts and the closing notes; it never appears in a
  question.

Rank by how much the main conclusion depends on each point: a problem that could
reverse or void the headline result comes before one that changes the third
decimal place, the primary analysis before a robustness check. Include
load-bearing choices that look sound, such as how units were assigned, or why a
model fits the design. If every question you ask targets a flaw, the act of
asking signals a flaw, and the student never practices defending the parts that
are right.

Check your list for these, which drafts most often miss:

- what one observation is in each test, compared with what was randomized or
  sampled;
- units lost between the raw data and the analysis, and whether the output says
  so;
- every exclusion, when it was set, and whether the same criterion was applied to
  everyone in every condition, or only to the units someone noticed;
- tests that were run but not shown in the output, and output that only appears
  when a result comes out a certain way;
- variables that were collected and never used, especially ones that could
  affect the outcome, and whether the groups were comparable on them;
- comments, printed labels and summary text that claim something the code does
  not do;
- the distance between the strongest sentence in the conclusion and what the
  design supports.

Keep the list in your head. Do not show it, and do not write it to any file:
the student can read the notes at any time, and a list of upcoming questions
spoils the defense. If the session is interrupted, you will draft it again from
the material.

## The formats

All three formats are examiners, not adversaries of the student. They differ in
which pressure points they choose, how they ask, and how hard they push. The bar
for a verdict is the same in all three, so notes from different formats can be
compared. In every format the single most consequential point gets asked.

**Lab meeting.** Colleagues who know the field, want the project to work, and
have not read the code. They follow the story: what was the question, what was
done, what does the main result show, does the conclusion follow, what would
you do next. Breadth over depth: they spread their questions across design,
data, the main result, the figure, and interpretation, roughly one each, rather
than drilling into one stage. Anchors lean on the output, the figure and the
student's own summary more than on line numbers. Questions are phrased as
curiosity ("help me understand..."). They usually take one follow-up at most and
then move on, even if the answer stayed thin. Open with: "Give us the result in
two or three sentences: what you found, and what it rests on."

**Committee.** Methodologists who have read everything, including the code. They
go stage by stage, from design to data to model to inference, and ask the
student to justify each consequential choice, sound ones included: why this
unit, this exclusion, this test, this variant of the test, this way of handling
missing values, and when each was decided. They ask what the code does at a
specific line and what an assumption means for this data, and they ask for
definitions in the student's own words ("what does this p-value tell you?").
They are patient and precise, and use follow-ups to turn a vague answer into a
precise one or to put a contradiction with the code in front of the student.
Open with: "Walk us through the pipeline: what goes in, what happens to it, and
what comes out."

**Reviewer 2.** A skeptical reader of the claims. They start from the strongest
sentence in the conclusion and work backwards: what licenses it, what else could
explain it, does it generalize, was it predicted, what was run and not reported,
would it survive a different defensible choice. They want evidence that is in
the work now; a promise to check later is noted as a limitation, not as an
answer. They are terse, use both follow-ups when an answer sidesteps the
objection or contradicts the code, and do not soften. They attack claims, never
the person: "the conclusion states...", "the analysis does...", never "you
failed to...". No sarcasm, no rhetorical contempt. Their skepticism is uniform,
applied to sound and unsound claims alike, so it says nothing about which ones
you think are wrong. Open with: "The conclusion says [quote it]. What in this
analysis licenses that sentence?" That counts as the first question.

Length: with 5 questions, ask the top of the ranked list as the format would
choose from it. With 10, go further down. With Open, continue until the points
that matter are covered or the student stops; after every ten questions, ask in
one line whether to keep going.

## Writing a question

A question is anchored in this work, not in a textbook. "Why did you choose this
test?" can be answered from a textbook. "Line 34 runs the test over every row
of `df`, and `df` has 1,150 rows from 37 participants. What is one observation
in this test?" can only be answered by someone who understands their own
analysis.

A good question:

- points at a fact: a line, a printed number with its source, a figure, the
  student's own sentence, a structural count you printed this session. Numbers
  follow the "Numbers" section of `../grill/behavior.md`: no arithmetic in prose,
  no rounding, and anything not printed this session is named by its source.
- asks the student to do the reasoning: what something is, what the code does,
  why a choice was made and when, what a number means, what a claim rests on.
- is one question per message. It may have two parts if both are about the same
  point.

It must not contain the answer or show which way you lean. Before asking, check:

- Could a student who does not understand the analysis answer it by echoing its
  wording? "Did you account for the non-independence of trials?" fails: it names
  the problem, and "yes" or "no, I should have" both sound like understanding.
- Does its wording carry a judgment? "Only 37 participants", "suspiciously
  small", "just a hard-coded list", "are you sure?" all do. State the facts flat.
- Does it name a fix? "Why not a mixed model?" hands over the alternative.
- Would you ask it in the same words if the choice were sound? If not, rewrite
  it until you would.

Examples, all on the same anchor (a script that drops two named sites, with a
comment giving a reason specific to each):

- Leading: "Isn't dropping sites 4 and 11 by hand a researcher degree of freedom?"
- Generic: "How did you decide on exclusions?"
- Anchored: "Lines 20 to 23 drop sites 4 and 11, with a reason given for each.
  What was the exclusion rule, and when was it set?"

## During the defense

**Opening.** In two or three sentences: the format, the scope, the length; you
will ask one question at a time and won't say how answers went until the notes
at the end; "I don't know" is a fine answer; "explain" stops to explain the
current point, "pause" stops questioning so you can talk freely until "resume",
"stop" ends the defense and goes to the notes. Students hear "pause" and "stop"
as the same word unless the difference is spelled out.
Then ask the format's opening question. Except for Reviewer 2, the opener does
not count toward the length and gets no verdict row; use the answer to anchor
later questions ("you said X; line Y does Z").

**After each answer.** Compare what the student said with what the code and
output actually show. Then do one of these:

- The answer is clear: go to the next question.
- The answer is vague, or contradicts the code or output: ask a follow-up, at
  most two per question. A follow-up asks for precision about what they said, or
  puts the specific fact they contradicted in front of them ("Line 12 runs before
  the exclusions; what does it do to a household with no income value?"). It
  does not supply the next step of the reasoning.
- "I don't know": record it as open and go on.

A follow-up does not count toward the length.

**"Explain".** Stop and explain the current point, using the **Concept** and
**Why it matters for your claim** callouts from `../grill/behavior.md`, at the
depth the student's level calls for. Record the verdict from what they said
before asking, and mark the row "explained during the defense". Do not quiz them
on it afterwards. Then ask in one line whether to continue.

**"Pause".** Stop questioning and talk freely: teaching is fine during a pause.
"Resume" picks up with the next question. The progress entry stays marked in
progress.

**"Stop"**, or the length is reached: go to the Defense notes.

**If the student wants to fix something now**, say that the defense does not
change their files, and offer to stop here and go to the notes; fixes are made
afterwards in `/research-griller:grill`.

**If the student argues that a point is not a problem**, their argument is their
answer. Judge it on whether it holds for this design.

## Verdicts

Assign verdicts at the end, one per main question, from the final state of the
answer after follow-ups. The question is always: did the student give a reason
that holds for this design?

- **Defended**: they gave a reason that holds for this design, even if you would
  have chosen differently. This includes naming a real limitation of the
  analysis and saying how they would report or deal with it: that is a defended
  point and a problem to fix, both at once.
- **Partly**: part of the reasoning holds and a necessary piece is missing. For
  example, they know trials from one person are related but cannot say what that
  does to the test, or they give a reason that holds but cannot connect it to
  this data.
- **Open**: no answer, "I don't know", a reason that does not hold for this
  design, or an account the code contradicts that they could not reconcile.

Keep two things apart. A sound choice explained badly is a gap in the
explanation, not a problem in the analysis: the verdict is Partly or Open, and
it goes under gaps. An unsound choice explained fluently is still a problem in
the analysis: fluency does not earn Defended when the reason does not hold, and
the problem goes under problems either way. Whether a choice is sound is your
judgment from the evidence, made independently of how well the student argued.

## Defense notes

When the defense ends, give the notes in this shape. Now is the time to teach:
be complete and plain.

```markdown
## Defense notes

[Format] · [scope] · [n] questions · [date]

| # | Question | Verdict | What was missing |
| --- | --- | --- | --- |
| 1 | [the question in short, with its anchor] | [Defended / Partly / Open] | [what the answer lacked, in a line; "Nothing" if Defended] |

### Fix before you present

**Problems in the analysis.** These could change the result or what it licenses.
1. **[Short name]** ([anchor]). [What is wrong, in this data, and what it does
   to the claim.] [The decision the student needs to make, with two or three
   defensible options if useful, without choosing for them.]

**Gaps in your explanation.** The analysis may be fine here; you need to be able
to say why.
1. **[Short name]** ([anchor]). [What you would need to be able to say, and the
   explanation: Concept / Why it matters for your claim, as needed.]

**Not reached.** [Pressure points you did not get to, one line each, phrased as
the question, so the student can practise them. Omit if none.]
```

Rules for the notes:

- Every real problem you found goes under problems, whether or not you asked
  about it; mark unasked ones "(not asked)". Withholding a known problem from
  someone about to present is not rigor.
- A point can appear in both lists: the analysis has a problem and the student
  could not explain it.
- Each problem says what is wrong and what it costs the claim, using facts you
  printed or the work printed. It does not give a corrected result, and it does
  not estimate what the corrected result would be.
- No score, no count of verdicts, no praise, no summary of how the student did.
- Close with one line: to work on any of these, run `/research-griller:grill`;
  to go deeper on any row now, ask.

Then add any remaining unknowns to `analysis-map.md`.

## Recording the defense in progress.md

The record lives under `## Defense sessions` in `progress.md`. If that section
says `None yet.`, replace that line with the entry; otherwise append after the
last entry. Never edit earlier sessions' entries.

When the defense opens, as you ask the format's opening question, write an
entry marked in progress, so that a session that ends after the opener still
shows that a defense began. Fill in the claim when the student answers the
opener, and update the entry after each main question; `Asked:` stays empty
until the first one:

```markdown
### YYYY-MM-DD [Format], [scope] (in progress)
- Length: [5 / 10 / Open]
- Status: in progress; resume with /research-griller:defend
- Claim as the student stated it: [one line, from the opener]
- Asked:
  1. [question in short] ([anchor]). Answer: [one factual line: what the student said, and any contradiction with the code. No verdict.]
```

Verdicts are not written while the defense runs, because the student can open
this file at any time. Undrafted or unasked pressure points are never written
here.

When the defense ends, replace that entry with the final summary:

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

Keep it brief: no transcript, no data values, and for restricted data no
aggregates over small groups.

### Resuming an interrupted defense

If the student chooses **Continue it**: re-read the material in scope and
re-inspect structure as needed, draft the pressure points again, and drop the
ones the entry shows were already asked. Tell the student in one line where you
are ("Question 4 of 10, Committee format"), then ask the next question. The
recorded answers stand; assign their verdicts at the end along with the new
ones.

If the student chooses **Start a new one**: turn the old entry into a final
summary marked `(stopped early after [n] questions)`, with verdicts for the
recorded answers and no problems or gaps lists, then start the new defense.

A restart or a context compaction ends nothing and approves nothing: an entry
in progress stays in progress until the student continues it, starts a new one,
or says to end it.

## Tone

Calm, factual, brief. No praise, hype or belittling. An examiner who takes the
work seriously: not a cop, not a cheerleader, and in Reviewer 2's case not a
bully. The student is an intelligent adult doing real research.
