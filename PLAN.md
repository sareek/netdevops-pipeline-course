# Course plan and progress

This file is the build log. Anyone (or any future session) continuing the course starts here.

## Progress

| Day | Topic | Status | Snapshot |
|-----|-------|--------|-----|
| 1 | Two FRR routers, one link, ping test | Done 2026-12-15 (PR #1) | branch `day-01` |
| 2 | Plan file (`network.yml`) + Jinja2 templates render `frr.conf` | Done 2026-12-15 (PR #4) | branch `day-02` |
| 3 | GitHub Actions: deploy lab + run tests on every pull request | Done 2026-12-16 (PR #5) | branch `day-03` |
| 4 | OSPF between r1 and r2 (loopbacks reachable), tests for neighbor state and routes | Done 2026-12-17 (PR #6) | branch `day-04` |
| 5 | BGP (eBGP r1 AS 65001, r2 AS 65002), tests for session Established and prefixes | Done 2026-12-18 (PR #7) | branch `day-05` |
| 6 | VLANs (switch sw1, hosts h10/h20, r1 router on a stick), tests | Done 2026-12-19 (PR #8) | branch `day-06` |
| 7 | README diagram, start-to-end guide, docs tests | Done 2026-12-20 (PR open) | branch `day-07` |
| 8 | Demo PR with a bad change that CI blocks | Next | |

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

## Day 8 details (next)

- Goal: a pull request with a realistic bad change, left open as a live demo of the pipeline blocking it.
- Two kinds of bad change, so the lesson shows both jobs doing their part:
  1. Caught by `check` in seconds: a typo in the plan (for example h20 plugged into a VLAN 10 port, or r2's
     `eth1` in `10.0.13.0/24`). Lab job skipped.
  2. Caught only by `lab`: a change the plan checks can't see, for example removing `no bgp ebgp-requires-policy`
     from the template ("tightening security"). Plan checks pass; BGP sessions come up, but no routes are swapped,
     and the BGP and VLAN-from-r2 tests fail with clear messages.
- Lesson: how to read the red X, find the failing step and the `FAILED` line, fix it on the same branch, and watch it
  turn green. Keep one demo PR open (red) and link it from the README; fix the other in front of the reader.
- Branch protection ("require status checks to pass before merging") is a repo setting: the lesson shows Sarik
  where to turn it on himself (Settings, Branches). Don't change repo settings from Claude's side.
- Closing: the finished course summary, what to try next (more routers, a firewall, IPv6, Ansible or Nornir),
  and a README "Course complete" note. Merging: ask Sarik first; both CI jobs green on the Day 8 PR itself.

## Day 7 notes (done)

- README reordered; Mermaid diagram + text diagram; `docs/guide.md`; lessons 1 to 6 start with `git switch day-NN`.
- `tests/test_day07_docs.py`: 4 offline tests (links, course map, lesson parts, diagram vs plan). Code blocks and inline
  code are skipped by the link test. 45 tests in total (23 offline, 22 lab).

## Day 6 notes (done)

- The switch and hosts use `frrouting/frr:v8.4.1` with `cmd: sleep infinity` (no router programs), so no new image.
- Linux does the VLAN work: generated `setup.sh` per box, run by Containerlab `exec`. FRR adds addresses to
  `eth2.10`/`eth2.20` when they appear.
- Claude's sandbox kernel has no VLAN or bridge VLAN support, so Day 6 lab checks ran only on GitHub
  (scratch branch `ci-check-day01`): good plan 41 passed; h20 on a VLAN 10 port -> `check` fails; with the lab
  forced to run, h20's setup.sh fails (gateway outside its subnet) and 3 tests fail.

## Day 5 notes (done)

- Neighbors come from `links` via `render.bgp_neighbors()`, used by both the template and the lab tests.
- With OSPF and eBGP both on, the loopback route in use is BGP's (distance 20); Day 4's route test was
  changed to look for an OSPF route among the entries, since FRR's JSON order isn't a promise.
- Break case checked: same ASN on both -> offline test fails; in the lab the session comes up as iBGP
  (distance 200), OSPF wins, and only `test_bgp_route_wins_over_ospf` notices.
