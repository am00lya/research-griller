---
name: reset
description: Reset this project's Research Griller notes (profile, progress, analysis map) after a preview and explicit confirmation, with a backup. Keeps the decision log unless the student asks to remove it.
disable-model-invocation: true
---

# Reset Research Griller notes

The student invoked this to start the grilling notes over for the current
project. A reset removes `profile.md`, `progress.md` and `analysis-map.md` from
the project's `.research-griller/` directory. Removing the profile switches
grilling off: later sessions start as ordinary sessions, and grilling comes
back only when the student runs `/research-griller:grill`, which starts
onboarding from the beginning.

`decisions.md` is kept by default. It is the student's record of analytic
decisions, the closest thing they have to a preregistration trail and the source
for a methods section, so losing it costs far more than losing learning notes.
Include it only when the student has clearly asked, in their own words, to
remove the decision log too.

The work is done by a helper script with two steps. The preview changes nothing
and returns a fingerprint of the current notes. The apply step needs that exact
fingerprint, so a confirmation cannot land on another project or on notes that
changed after the student saw the preview. Use the script rather than deleting
files yourself; on any error, stop and report it instead of improvising.

The script is `reset.py`, in the same directory as this SKILL.md (Claude Code
shows that directory as the skill's base directory). The commands below locate
it through `${CLAUDE_PLUGIN_ROOT}`, which Claude Code normally replaces with the
plugin's folder. If the command you are about to run still contains the literal
text `${CLAUDE_PLUGIN_ROOT}`, the variable was not expanded: use the absolute
path of `reset.py` in this skill's base directory instead, quoted.

## 1. Preview

Run the preview with the absolute path of the student's current working
directory, quoted (paths often contain spaces). Add `--include-decisions` only
if the student asked to remove the decision log.

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/skills/reset/reset.py" preview --cwd "<absolute working directory>"
```

The script prints JSON. If `status` is `no_state`, tell the student there are no
Research Griller notes for this project and stop. If `status` is `error`, show
the message and stop.

## 2. Show the student what will happen

Using the preview, tell the student plainly:

- the project and state directory (`project`, `state_dir`);
- which files will be removed (`will_remove`);
- whether the decision log is kept or removed (`decision_log`), stated in its
  own sentence so it cannot be missed;
- that every note present is first copied to a new timestamped folder under
  `backup_parent`;
- that data, code, outputs and git history are not touched;
- that grilling is off afterwards until they run `/research-griller:grill`.

Then ask for confirmation with the AskUserQuestion tool: one question, single
select, header `Reset`, asking whether to reset the notes for the named project.
Options: **Cancel** (change nothing) and **Reset notes** (back up, then remove the
listed files). When the decision log is included, label the second option
**Reset notes and delete decision log** so the choice carries its consequence.
If the picker is unavailable, ask the same question in text.

Only an explicit choice of the reset option confirms. Invoking this skill,
silence, an unclear reply, or permission to run tools is not confirmation.
Cancel ends the skill with nothing changed.

## 3. Apply

After the student confirms, run the apply step with the same working directory,
the same `--include-decisions` choice, and the preview's exact `fingerprint`:

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/skills/reset/reset.py" apply --cwd "<absolute working directory>" --fingerprint "<fingerprint>"
```

When the student asked to remove the decision log, both steps carry the flag:

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/skills/reset/reset.py" apply --cwd "<absolute working directory>" --include-decisions --fingerprint "<fingerprint>"
```

If it reports a fingerprint mismatch, the notes or the target changed since the
preview: run the preview again, show it, and ask again. If it reports any other
error, show the message, including any backup path it names, and do not claim
the reset happened.

## 4. Afterwards

On success, show the backup folder (`backup`), list what was removed, and say
whether the decision log was kept. Tell the student that grilling is now off
for this project: later sessions start normally, and running
`/research-griller:grill` turns it back on and starts onboarding from the
beginning.

Treat the backup as a historical copy. Do not rebuild the removed notes from the
backup or from this conversation; old preferences, progress and pending
decisions were reset on purpose.
