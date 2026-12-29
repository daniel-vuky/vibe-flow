#!/usr/bin/env python3
"""SubagentStart hook: notes the model an agent runs on, in docs/superpowers/agents.jsonl.

The lead reads it to see that the model of the settings did the work. Only where Git ignores that file,
so other projects are left alone. Prints nothing: Codex would give the output to the agent.
"""

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

LOG = "docs/superpowers/agents.jsonl"


def git(cwd: str, *args: str) -> "subprocess.CompletedProcess[str]":
    return subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, check=False)


def main() -> int:
    try:
        event = json.load(sys.stdin)
        top = git(event["cwd"], "rev-parse", "--show-toplevel").stdout.strip()
        if not top or git(top, "check-ignore", "-q", LOG).returncode != 0:
            return 0
        line = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        line.update({key: str(event.get(key, "")) for key in ("model", "agent_type", "agent_id")})
        path = Path(top) / LOG
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as out:
            out.write(json.dumps(line) + "\n")
    except (ValueError, KeyError, TypeError, OSError):
        pass  # without a line in the log the lead stops and says so
    return 0


if __name__ == "__main__":
    sys.exit(main())
