# Course plan and progress

This file is the build log. Anyone (or any future session) continuing the course starts here.

## Progress

| Day | Topic | Status | Snapshot |
|-----|-------|--------|-----|
| 1 | Two FRR routers, one link, ping test | Done 2026-12-15 (PR #1) | branch `day-01` |
| 2 | Plan file (`network.yml`) + Jinja2 templates render `frr.conf` | Done 2026-12-15 (PR #4) | branch `day-02` |
| 3 | GitHub Actions: deploy lab + run tests on every pull request | Done 2026-12-16 (PR #5) | branch `day-03` |
| 4 | OSPF between r1 and r2 (loopbacks reachable), tests for neighbor state and routes | Done 2026-12-17 (PR #6) | branch `day-04` |
| 5 | BGP (eBGP r1 AS 65001, r2 AS 65002), tests for session Established and prefixes | Done 2026-12-18 (PR open) | branch `day-05` |
| 6 | VLANs (add a switch/host side), tests | Next | |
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

## Day 6 details (next)

- Goal: a switch with hosts, split into VLANs, and r1 routes between them ("router on a stick").
- Lab: add a Linux bridge node `sw1` (VLAN-aware bridge, `vlan_filtering 1`) and two hosts `h10`, `h20`
  (`alpine` or `network-multitool` image, pinned), cabled to `sw1`. r1 gets a new port `eth2` to `sw1` as a
  trunk, with sub-interfaces `eth2.10` and `eth2.20` (VLAN 10 and 20, gateway addresses).
  Check first that FRR's container can carry sub-interfaces in Containerlab (create them with `ip link` in
  the topology's `exec`, FRR only adds the addresses).
- Plan: a `vlans:` section (id, name, subnet, gateway on r1) and host ports (`access` VLAN). Render the
  switch's and hosts' setup from the plan too, so the plan stays the single source of truth.
- Offline tests: VLAN ids 1 to 4094 and unique, each host's IP is inside its VLAN's subnet, gateway inside
  the subnet, no two VLANs share a subnet.
- Lab tests: each host pings its gateway; h10 reaches h20 only through r1 (traceroute shows the gateway hop);
  r2 reaches each VLAN subnet (r1 announces the VLAN subnets in BGP, so the Day 5 work is reused).
- Exercise: put h20 in VLAN 10 by mistake (wrong subnet), watch `check` fail.
- Keep CI time under about 2 minutes. Merging: ask Sarik first; both CI jobs green.

## Day 5 notes (done)

- Neighbors come from `links` via `render.bgp_neighbors()`, used by both the template and the lab tests.
- With OSPF and eBGP both on, the loopback route in use is BGP's (distance 20); Day 4's route test was
  changed to look for an OSPF route among the entries, since FRR's JSON order isn't a promise.
- Break case checked: same ASN on both -> offline test fails; in the lab the session comes up as iBGP
  (distance 200), OSPF wins, and only `test_bgp_route_wins_over_ospf` notices.
