"""Append Slopwatch feedback to Antigravity's PostToolUse result."""

import json
from pathlib import Path
import subprocess
import sys


def check(event):
    path = event["toolCall"]["args"].get("Path", "")
    if event.get("error") or not path.lower().endswith((".cs", ".csproj", ".props")):
        return {}

    # Antigravity ignores hooks that exit nonzero, including Slopwatch's exit 2.
    try:
        scan = subprocess.run(
            ["dotnet", "slopwatch", "analyze", "-d", ".", "--hook"],
            cwd=Path(__file__).resolve().parent.parent,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=25,
        )
        if scan.returncode == 0:
            return {}
        feedback = scan.stderr.strip() or scan.stdout.strip() or f"Exit {scan.returncode}"
    except (OSError, subprocess.TimeoutExpired) as error:
        feedback = f"Check could not run. {error}"

    return {"overwriteResult": f"{event['result']}\n\nSlopwatch\n{feedback}"}


if __name__ == "__main__":
    json.dump(check(json.load(sys.stdin)), sys.stdout)
