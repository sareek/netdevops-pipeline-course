# Course plan and progress

This file is the build log. Anyone (or any future session) continuing the course starts here.

## Progress

| Day | Topic | Status | Snapshot |
|-----|-------|--------|-----|
| 1 | Two FRR routers, one link, ping test | Done 2026-12-15 (PR #1) | branch `day-01` |
| 2 | Plan file (`network.yml`) + Jinja2 templates render `frr.conf` | Next | |
| 3 | GitHub Actions: deploy lab + run tests on every pull request | | |
| 4 | OSPF between r1 and r2 (loopbacks reachable), tests for neighbor state and routes | | |
| 5 | BGP (eBGP r1 AS 65001, r2 AS 65002), tests for session Established and prefixes | | |
| 6 | VLANs (add a switch/host side), tests | | |
| 7 | README diagram, finished guide | | |
| 8 | Demo PR with a bad change that CI blocks | | |

## How each day is built (conventions)

- Branch `day-NN` from `main`, small commits in `type(area): message` style.
- Pull request `day-NN` -> `main` titled "Day N: ...", description with what/why/how to test.
- Merge with a merge commit (keeps the day's commits visible). Keep branch `day-NN` as the day's snapshot.
- Tags and branch deletes can't be pushed from Claude's build environment, so tagging is the learner's homework (`day-NN-done`).
- Real-lab check: Containerlab can't run in Claude's sandbox (no kernel modules), so each day is checked
  locally with plain Docker and then on a GitHub runner. From Day 3 the CI workflow does this on every PR.
- Leftover branch `ci-check-day01` (temporary runner check, Day 1) can be deleted on GitHub.
- Each day adds `docs/lessons/day-NN.md` with: goal, why, new words, files, steps with expected
  output, "if this fails", try it yourself, check questions with answers, how it was saved in Git, next day.
- Update `README.md` course map, `CHANGELOG.md`, `docs/glossary.md` and this file.
- Run the lab and the tests before merging. Router image pinned: `frrouting/frr:v8.4.1` (Docker Hub).

## Day 2 details (next)

- Add `network.yml`: routers with hostname, loopback, interfaces (name, IP/prefix, description), links.
- Add `templates/frr.conf.j2` and `scripts/render.py` (PyYAML + Jinja2) writing `lab/configs/<r>/frr.conf`.
- Generated configs must match today's hand-written ones exactly (a test can compare them).
- Tests read expected IPs from `network.yml` instead of hard-coded `CASES`.
- Lesson: what YAML is, what a template is, "change one line, all configs update" exercise.
