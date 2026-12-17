# Course plan and progress

This file is the build log. Anyone (or any future session) continuing the course starts here.

## Progress

| Day | Topic | Status | Snapshot |
|-----|-------|--------|-----|
| 1 | Two FRR routers, one link, ping test | Done 2026-12-15 (PR #1) | branch `day-01` |
| 2 | Plan file (`network.yml`) + Jinja2 templates render `frr.conf` | Done 2026-12-15 (PR #4) | branch `day-02` |
| 3 | GitHub Actions: deploy lab + run tests on every pull request | Done 2026-12-16 (PR #5) | branch `day-03` |
| 4 | OSPF between r1 and r2 (loopbacks reachable), tests for neighbor state and routes | Done 2026-12-17 (PR open) | branch `day-04` |
| 5 | BGP (eBGP r1 AS 65001, r2 AS 65002), tests for session Established and prefixes | Next | |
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

## Day 5 details (next)

- Turn on `bgpd` in both `lab/configs/*/daemons`.
- Plan: add `bgp: {asn: 65001}` (r1) and `{asn: 65002}` (r2). Neighbors come from the plan's links: each
  router peers with the eth1 address at the other end, using the other router's ASN.
- Template: `router bgp <asn>`, `bgp router-id <loopback>`, `no bgp ebgp-requires-policy` (FRR 8 blocks eBGP
  routes without a policy; explain why in the lesson, or add a simple allow-all route-map instead), one
  `neighbor <ip> remote-as <asn>`, and `address-family ipv4 unicast` / `network <loopback>`.
- Teaching angle: OSPF is inside one network; BGP is between networks (companies, ISPs). Keep OSPF on, so the
  lesson can show `O` and `B` routes side by side and explain administrative distance (110 vs 20).
- Offline tests: ASNs are whole numbers in the private range 64512 to 65534, both ends of an eBGP link have
  different ASNs, every BGP router has a loopback to announce.
- Lab tests (marked `lab`): `show bgp summary json` peer state Established (wait up to 60 s), each router
  receives the other's loopback in `show bgp ipv4 unicast json`.
- Exercise: give r2 the wrong `remote-as` on r1's side (or same ASN on both) and watch CI's `check` job fail.
- Merging: ask Sarik first; the Day 5 PR must show both CI jobs green.
