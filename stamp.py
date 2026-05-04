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

repo_dir = Path(__file__).parent.resolve()
os.chdir(repo_dir)

with tempfile.TemporaryDirectory() as v_dir, tempfile.TemporaryDirectory() as o_dir:
    v_dir, o_dir = Path(v_dir), Path(o_dir)
    subprocess.run([sys.executable, "-m", "venv", str(v_dir)], check=True)
    bin_dir = v_dir / ("Scripts" if os.name == "nt" else "bin")
    python = bin_dir / ("python.exe" if os.name == "nt" else "python")

    subprocess.run([str(python), "-m", "pip", "install", "copier", "pre-commit"], capture_output=True, check=True)
    # Copy from upstream rather than this repository: repositories created
    # from the exemplar template don't share its history, so their commits
    # can't serve as the _commit that 'copier update' starts from.
    subprocess.run([str(python), "-m", "copier", "copy", "--vcs-ref=HEAD", "--quiet", "gh:bemanproject/exemplar", str(o_dir)] + sys.argv[1:], check=True)
    subprocess.run(["git", "rm", "-rf", "."], capture_output=True, check=True)
    for item in o_dir.iterdir():
        if item.is_dir(): shutil.copytree(item, repo_dir / item.name, dirs_exist_ok=True)
        else: shutil.copy2(item, repo_dir / item.name)
    subprocess.run(["git", "add", "."], capture_output=True, check=True)
    pc = bin_dir / ("pre-commit.exe" if os.name == "nt" else "pre-commit")
    subprocess.run([str(pc), "run", "--all-files"], capture_output=True)
    subprocess.run(["git", "add", "."], capture_output=True, check=True)
    subprocess.run(["git", "checkout", "-b", "stamp"], check=True)
    subprocess.run(["git", "commit", "-q", "-m", "Stamp out exemplar template"], check=True)
    print("Successfully stamped out exemplar template to the new branch 'stamp'.")
    print("Try 'git push origin stamp' to push the branch upstream,\nthen create a pull request.")
