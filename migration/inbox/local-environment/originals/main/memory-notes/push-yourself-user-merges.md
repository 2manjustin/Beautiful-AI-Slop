---
name: push-yourself-user-merges
description: On GitHub, Claude commits and pushes branches itself; the user does the merging
metadata:
  type: feedback
---

On 2026-12-23 the user said about the `2manjustin/Beautiful-AI-Slop` export: "push eveyrthing yourself let me jsut merge", and "for fuiture refrence i need to merge".
**Why:** they want no manual git steps except the final merge.
**How to apply:** push finished work to its own branch without asking about details; never merge into `main`. Layout choices are Claude's.

On 2026-12-23 the user chose to stay on GitHub's free plan, so `main` on the private `Beautiful-AI-Slop` repo has no enforced protection (rulesets need Pro).
**How to apply:** never push directly to, force-push or delete `main`; always use a branch and a pull request. Don't pitch the upgrade again unless they bring it up.
