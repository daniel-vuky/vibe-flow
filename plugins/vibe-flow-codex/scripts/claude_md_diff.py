#!/usr/bin/env python3
"""Shows what setup would change in a project. Writes nothing."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import claude_md  # noqa: E402


def main() -> int:
    args = claude_md.parser(__doc__).parse_args()
    try:
        plan = claude_md.make_plan(args)
    except claude_md.Refused as why:
        print(f"refused: {why}")
        return 2
    except (OSError, UnicodeError) as why:
        print(f"refused: {why}")
        return 2
    print(claude_md.show(plan))
    return 0


if __name__ == "__main__":
    sys.exit(main())
