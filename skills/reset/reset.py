"""Reset Research Griller's learning notes for one project, in two steps.

  preview  Read-only. Lists what would be reset and prints a fingerprint of
           the current notes.
  apply    Requires the fingerprint from a preview. Writes a timestamped
           backup of every note, then removes the notes being reset.

By default the reset covers profile.md, progress.md and analysis-map.md and
keeps decisions.md, because the decision log is a research record rather than
a learning note. Pass --include-decisions to both steps to remove it as well.

The fingerprint covers the state directory's path, whether the decision log is
included, and the bytes of every note. A confirmation therefore cannot be
applied to a different project, to a different reset scope, or to notes that
changed after the preview.

Output is one JSON object on stdout. Exit status is 0 on success and 1 on error.
Python 3.8+ standard library only.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile


sys.dont_write_bytecode = True
# Share the state lookup with the SessionStart hook so both agree on which
# directory belongs to the project.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "hooks"))
from session_start import STATE_FILES, locate_state  # noqa: E402


LEARNING_NOTES = ("profile.md", "progress.md", "analysis-map.md")
DECISION_LOG = "decisions.md"
BACKUP_DIR_NAME = "backups"


class ResetError(Exception):
    """A reset could not proceed or did not complete."""


def targets(include_decisions):
    return LEARNING_NOTES + ((DECISION_LOG,) if include_decisions else ())


def resolve_cwd(cwd):
    path = Path(cwd)
    if not path.is_absolute():
        raise ResetError("--cwd must be an absolute path.")
    path = path.resolve()
    if not path.is_dir():
        raise ResetError("--cwd is not an existing directory: {}".format(path))
    return path


def find_state(cwd):
    state, problem = locate_state(cwd)
    if state is not None and problem is not None:
        raise ResetError(
            "Refusing to use {} because it {}. Nothing was changed.".format(state, problem)
        )
    return state


def read_notes(state):
    """Return {name: bytes} for every note present. Rejects non-regular files."""
    notes = {}
    for name in STATE_FILES:
        path = state / name
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            continue
        if not stat.S_ISREG(mode):
            kind = "a symlink" if stat.S_ISLNK(mode) else "not a regular file"
            raise ResetError(
                "Refusing to reset: {} is {}. Nothing was changed.".format(path, kind)
            )
        notes[name] = path.read_bytes()
    return notes


def fingerprint(state, notes, include_decisions):
    digest = hashlib.sha256()
    digest.update(b"research-griller-reset-v1\0")
    digest.update(str(state).encode("utf-8") + b"\0")
    digest.update(b"include-decisions\0" if include_decisions else b"keep-decisions\0")
    for name in STATE_FILES:
        data = notes.get(name)
        digest.update(name.encode("utf-8") + b"\0")
        if data is None:
            digest.update(b"absent\0")
        else:
            digest.update(b"present\0" + str(len(data)).encode("ascii") + b"\0" + data)
    return digest.hexdigest()


def preview(cwd, include_decisions=False):
    cwd = resolve_cwd(cwd)
    state = find_state(cwd)
    if state is None:
        return {
            "status": "no_state",
            "cwd": str(cwd),
            "summary": "No .research-griller directory was found for this project. "
                       "There is nothing to reset.",
        }
    notes = read_notes(state)
    reset_files = [name for name in targets(include_decisions) if name in notes]
    missing = [name for name in targets(include_decisions) if name not in notes]
    if DECISION_LOG not in notes:
        decision_log = "absent"
    elif include_decisions:
        decision_log = "removed"
    else:
        decision_log = "kept"

    lines = []
    if reset_files:
        lines.append("Will remove: " + ", ".join(reset_files) + ".")
    else:
        lines.append("None of the notes in scope exist, so nothing would be removed.")
    if decision_log == "kept":
        lines.append("The decision log (decisions.md) is not included: it will be kept unchanged.")
    elif decision_log == "removed":
        lines.append("The decision log (decisions.md) is included: it will be removed.")
    else:
        lines.append("There is no decision log (decisions.md) in this project.")
    if reset_files:
        lines.append(
            "Before anything is removed, every note present ({}) is copied to a new "
            "timestamped folder under {}.".format(
                ", ".join(sorted(notes)), state / BACKUP_DIR_NAME
            )
        )
    lines.append("Data, code, outputs and git history are not touched.")

    return {
        "status": "preview",
        "project": str(state.parent),
        "state_dir": str(state),
        "will_remove": reset_files,
        "not_present": missing,
        "decision_log": decision_log,
        "include_decisions": include_decisions,
        "backup_parent": str(state / BACKUP_DIR_NAME),
        "fingerprint": fingerprint(state, notes, include_decisions),
        "summary": " ".join(lines),
    }


def apply(cwd, expected, include_decisions=False):
    cwd = resolve_cwd(cwd)
    state = find_state(cwd)
    if state is None:
        raise ResetError("No .research-griller directory was found. Nothing was changed.")
    notes = read_notes(state)
    current = fingerprint(state, notes, include_decisions)
    if not isinstance(expected, str) or expected.strip().lower() != current:
        raise ResetError(
            "Fingerprint does not match this project's current notes and reset scope. "
            "The notes, the project or the scope changed since the preview. "
            "Nothing was changed; run the preview again."
        )
    reset_files = [name for name in targets(include_decisions) if name in notes]
    if not reset_files:
        return {
            "status": "nothing_to_reset",
            "project": str(state.parent),
            "state_dir": str(state),
        }

    backup_parent = state / BACKUP_DIR_NAME
    if backup_parent.is_symlink() or (backup_parent.exists() and not backup_parent.is_dir()):
        raise ResetError(
            "{} must be a real directory. Nothing was changed.".format(backup_parent)
        )
    backup_parent.mkdir(mode=0o700, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("reset-%Y%m%dT%H%M%SZ-")
    # mkdtemp never reuses an existing folder, so earlier backups stay intact.
    backup = Path(tempfile.mkdtemp(prefix=stamp, dir=str(backup_parent)))

    try:
        for name, data in sorted(notes.items()):
            with open(str(backup / name), "xb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
    except OSError as error:
        raise ResetError(
            "Backup failed, so no notes were removed. Partial backup at {}. {}".format(
                backup, error
            )
        )

    # Another session may have written the notes while we were copying them.
    if fingerprint(state, read_notes(state), include_decisions) != current:
        raise ResetError(
            "Notes changed during the backup, so none were removed. "
            "Backup at {}. Run the preview again.".format(backup)
        )

    removed = []
    try:
        for name in reset_files:
            (state / name).unlink()
            removed.append(name)
    except OSError as error:
        raise ResetError(
            "Reset stopped part way. Removed: {}. Full backup at {}. {}".format(
                ", ".join(removed) or "nothing", backup, error
            )
        )

    return {
        "status": "reset",
        "project": str(state.parent),
        "state_dir": str(state),
        "removed": removed,
        "decision_log": "removed" if DECISION_LOG in removed
        else ("kept" if DECISION_LOG in notes else "absent"),
        "backup": str(backup),
        "backed_up": sorted(notes),
    }


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Preview or apply a reset of Research Griller notes."
    )
    sub = parser.add_subparsers(dest="command")
    sub.required = True
    for name, text in (
        ("preview", "List what would be reset and print a fingerprint. Changes nothing."),
        ("apply", "Back up and reset the notes. Requires the preview's fingerprint."),
    ):
        command = sub.add_parser(name, help=text, description=text)
        command.add_argument("--cwd", required=True,
                             help="Absolute path of the student's working directory.")
        command.add_argument("--include-decisions", action="store_true",
                             help="Also remove decisions.md (kept by default).")
        if name == "apply":
            command.add_argument("--fingerprint", required=True,
                                 help="The fingerprint printed by the preview.")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        if args.command == "preview":
            result = preview(args.cwd, args.include_decisions)
        else:
            result = apply(args.cwd, args.fingerprint, args.include_decisions)
    except (ResetError, OSError, ValueError) as error:
        print(json.dumps({"status": "error", "message": str(error)}, indent=2))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
