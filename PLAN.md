# Course plan and progress

This file is the build log. Anyone (or any future session) continuing the course starts here.

## Progress

| Day | Topic | Status | Snapshot |
|-----|-------|--------|-----|
| 1 | Two FRR routers, one link, ping test | Done 2026-12-15 (PR #1) | branch `day-01` |
| 2 | Plan file (`network.yml`) + Jinja2 templates render `frr.conf` | Done 2026-12-15 (PR #4) | branch `day-02` |
| 3 | GitHub Actions: deploy lab + run tests on every pull request | Done 2026-12-16 (PR open) | branch `day-03` |
| 4 | OSPF between r1 and r2 (loopbacks reachable), tests for neighbor state and routes | Next | |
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
  locally with plain Docker and then on a GitHub runner. Since Day 3, CI (`.github/workflows/ci.yml`) does
  this on every PR: a day's PR must show both CI jobs green before Sarik is asked to merge.
- Merging: Sarik decides. Each day's report asks him whether to merge that day's PR; merge only on his yes
  for that day. Scheduled runs never merge.
- Leftover branch `ci-check-day01` (temporary runner check, Day 1) can be deleted on GitHub.
- Each day adds `docs/lessons/day-NN.md` with: goal, why, new words, files, steps with expected
  output, "if this fails", try it yourself, check questions with answers, how it was saved in Git, next day.
- Update `README.md` course map, `CHANGELOG.md`, `docs/glossary.md` and this file.
- Run the lab and the tests before merging. Router image pinned: `frrouting/frr:v8.4.1` (Docker Hub).

## Day 4 details (next)

- Turn on the `ospfd` daemon in `lab/configs/*/daemons` (generate daemons from the plan or edit both).
- Plan: add an `ospf:` section per router (router-id = loopback, area 0, interfaces eth1 + lo). Template renders
  `router ospf` and `ip ospf area 0` lines; eth1 as point-to-point to speed up adjacency.
- Offline tests: every OSPF router has a router-id, router-ids are unique, both ends of a link are in the same area.
- Lab tests (marked `lab`): `show ip ospf neighbor json` shows Full on both routers (wait up to about 60 s),
  r1 has an OSPF route to 2.2.2.2/32 and back, and `ping -I lo` loopback to loopback works.
- Lesson: what routing is, why the loopbacks were unreachable on Days 1 to 3, OSPF neighbors and states in
  plain words; exercise: put r2's eth1 in area 1 and watch CI fail.
- CI already runs everything; the Day 4 PR must show both jobs green before asking Sarik to merge.
