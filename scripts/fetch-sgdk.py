#!/usr/bin/env python3
"""Fetch the locked SGDK revision without resetting local edits."""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent


def main():
    dep = json.loads((ROOT / "dependencies.lock.json").read_text())
    sdk = ROOT / "toolchain/SGDK"
    if not sdk.exists():
        subprocess.run(["git", "init", str(sdk)], check=True)
        subprocess.run(["git", "-C", str(sdk), "remote", "add", "origin", dep["url"]], check=True)
        subprocess.run(["git", "-C", str(sdk), "sparse-checkout", "set", "--cone",
                        "bin", "inc", "lib", "res", "src",
                        "tools/bintos", "tools/convsym", "tools/sjasm"], check=True)
    if not (sdk / ".git").exists():
        raise SystemExit(f"{sdk} is not an SGDK checkout")

    def git(*args, **kwargs):
        return subprocess.run(["git", "-C", str(sdk), *args], text=True, **kwargs)

    commit = dep["commit"]
    head = git("rev-parse", "--verify", "HEAD", capture_output=True).stdout.strip()
    if head == commit:
        return
    if git("status", "--porcelain", capture_output=True, check=True).stdout:
        raise SystemExit(f"{sdk} has local edits, move them aside before changing revision")
    git("fetch", "--depth=1", "--filter=blob:none", "origin", commit, check=True)
    git("checkout", "--detach", commit, check=True)


if __name__ == "__main__":
    main()
