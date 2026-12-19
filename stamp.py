#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

if "-h" in sys.argv or "--help" in sys.argv:
    print("stamp.py -- beman exemplar template library creation tool\n\n"
          "This script is intended to be run on a fork of exemplar.\n\n"
          "It sets up copier, runs it on the copier template at the head of\n"
          "upstream exemplar's default branch, replaces the repository's\n"
          "current contents with the result, runs pre-commit, switches to a new\n"
          "branch 'stamp', and creates a git commit.\n\n"
          "All parameters are passed through to the copier invocation.")
    sys.exit(0)


def run(cmd, quiet=False):
    """Run cmd; if it fails, report it and exit with its exit status.

    With quiet=True the command's output (stdout and stderr, interleaved) is
    captured and only shown, on stderr, if the command fails. Otherwise the
    command's output goes straight to the terminal.
    """
    if quiet:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    else:
        result = subprocess.run(cmd)
    if result.returncode != 0:
        if quiet:
            print(result.stdout, file=sys.stderr, end="" if result.stdout.endswith("\n") else "\n")
        print(f"stamp.py: command failed with exit status {result.returncode}: {subprocess.list2cmdline([str(c) for c in cmd])}", file=sys.stderr)
        sys.exit(result.returncode)


repo_dir = Path(__file__).parent.resolve()
os.chdir(repo_dir)

with tempfile.TemporaryDirectory() as v_dir, tempfile.TemporaryDirectory() as o_dir:
    v_dir, o_dir = Path(v_dir), Path(o_dir)
    run([sys.executable, "-m", "venv", str(v_dir)])
    bin_dir = v_dir / ("Scripts" if os.name == "nt" else "bin")
    python = bin_dir / ("python.exe" if os.name == "nt" else "python")

    run([str(python), "-m", "pip", "install", "copier", "pre-commit"], quiet=True)
    # Copy from upstream rather than this repository: repositories created
    # from the exemplar template don't share its history, so their commits
    # can't serve as the _commit that 'copier update' starts from.
    run([str(python), "-m", "copier", "copy", "--vcs-ref=HEAD", "--quiet", "gh:bemanproject/exemplar", str(o_dir)] + sys.argv[1:])
    run(["git", "rm", "-rf", "."], quiet=True)
    for item in o_dir.iterdir():
        if item.is_dir(): shutil.copytree(item, repo_dir / item.name, dirs_exist_ok=True)
        else: shutil.copy2(item, repo_dir / item.name)
    run(["git", "add", "."], quiet=True)
    pc = bin_dir / ("pre-commit.exe" if os.name == "nt" else "pre-commit")
    subprocess.run([str(pc), "run", "--all-files"], capture_output=True)
    run(["git", "add", "."], quiet=True)
    run(["git", "checkout", "-b", "stamp"])
    run(["git", "commit", "-q", "-m", "Stamp out exemplar template"])
    print("Successfully stamped out exemplar template to the new branch 'stamp'.")
    print("Try 'git push origin stamp' to push the branch upstream,\nthen create a pull request.")
