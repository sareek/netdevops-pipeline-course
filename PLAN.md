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
| 6 | VLANs (switch sw1, hosts h10/h20, r1 router on a stick), tests | Done 2026-12-19 (PR open) | branch `day-06` |
| 7 | README diagram, finished guide | Next | |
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

## Day 7 details (next)

- README: a diagram of the whole lab drawn from text (Mermaid, which GitHub draws by itself), next to the ASCII one.
  Show r1, r2, sw1, h10, h20, the cables and port names, addresses, AS numbers and VLANs.
- A "Start to end" guide: from a fresh clone to `make test` green, then a change through a pull request.
- Tidy-up for first-time readers: README order (what, why, quick start, course map), a short "What you'll
  learn" list, consistent day headers, and check every lesson's commands still match the current files.
- Optional offline test: every lesson linked from the README course map exists (catches broken links).
- No network changes, so the test count stays 41. Merging: ask Sarik first; both CI jobs green.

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
