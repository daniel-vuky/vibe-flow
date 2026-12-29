#!/usr/bin/env python3
"""Writes the plan that claude_md_diff.py showed and the owner approved.

Takes the same options plus --plan. If anything changed since, the plan differs and nothing is written.
"""

import os
import stat
import sys
import tempfile
from pathlib import Path
from typing import List

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import claude_md  # noqa: E402


def prepare(change: "claude_md.Change") -> str:
    """Writes the new content next to the file, so that only renames are left to do."""
    change.path.parent.mkdir(parents=True, exist_ok=True)
    if change.old is not None:
        mode = stat.S_IMODE(change.path.stat().st_mode)
    else:
        mask = os.umask(0)
        os.umask(mask)
        mode = 0o666 & ~mask
    handle, temporary = tempfile.mkstemp(dir=str(change.path.parent), prefix=".vibe-flow-")
    with os.fdopen(handle, "wb") as out:
        out.write(change.new)
    os.chmod(temporary, mode)
    return temporary


def write(changes: "List[claude_md.Change]") -> None:
    ready: List[str] = []
    try:
        for change in changes:
            ready.append(prepare(change))
        for change in changes:
            now = change.path.read_bytes() if change.path.exists() else None
            if now != change.old:
                raise claude_md.Refused(f"{change.path} changed just now. Nothing was written.")
        for change, temporary in zip(changes, ready):
            os.replace(temporary, change.path)
            print(f"wrote {change.path}")
    finally:
        for temporary in ready:
            if os.path.exists(temporary):
                os.unlink(temporary)


def main() -> int:
    parser = claude_md.parser(__doc__)
    parser.add_argument("--plan", required=True, help="the plan ID the dry run printed")
    args = parser.parse_args()
    try:
        plan = claude_md.make_plan(args)
        if not plan.changes:
            print("Nothing to change.")
        elif plan.id() != args.plan:
            raise claude_md.Refused("this is not the plan that was approved. Run the dry run again and show the new diff.")
        else:
            write(plan.changes)
    except (claude_md.Refused, OSError, UnicodeError) as why:
        print(f"refused: {why}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
