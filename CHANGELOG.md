# Changelog

What changed on each day of the course, newest first.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [day-08] - 2026-12-21

### Added

- Two demo pull requests, aimed at the `day-08` branch so they never touch `main`: Demo 1 (a host typo caught by the plan check, then fixed forward to green, 49 tests with the extra host) and Demo 2 (turning FRR's eBGP safety net on, which passes every plan check but fails the BGP and VLAN tests on the routers; left red on purpose).
- `bgp_hint()` test helper: BGP failures now name the likely cause when a session is up but FRR discards routes for lack of a policy.
- README "Course complete" section with links to both demos.
- Day 8 lesson (reading a red X, fixing forward, branch protection, what to build next) and new glossary terms.

## [day-07] - 2026-12-20

### Added

- README: "What you'll learn", a Mermaid diagram of the whole lab (with a text version), and a quick start.
- `docs/guide.md`: start to end on one page, from a fresh clone to a change merged through a pull request.
- 4 offline docs tests: links to files work, every lesson is in the course map, every lesson has the standard parts, and the diagram shows every box, address, AS and VLAN in the plan. 45 tests in total.
- Day 7 lesson and new glossary terms (Markdown, README, Mermaid, diagram as code, docs as code, relative and broken links, regex, snapshot branch, fork).

### Changed

- Lessons 1 to 6 start with `git switch day-NN`, so their output matches the repo as it was that day.
- README reordered for first-time readers.

## [day-06] - 2026-12-19

### Added

- Switch `sw1` (a VLAN-aware Linux bridge) and hosts `h10` and `h20` in the lab, using the same image with the router programs off.
- `network.yml`: `vlans` (10 users, 20 servers, with gateways), `hosts` (addresses) and `switches` (access and trunk ports).
- `render.py` works out r1's VLAN sub-interfaces (`eth2.10`, `eth2.20`) from the trunk and each host's VLAN from its switch port, and writes a `setup.sh` per box from 3 new templates. r1 announces both VLAN subnets in BGP.
- 8 offline tests (VLAN numbers, separate subnets, known VLANs on ports, hosts on access ports with matching addresses, setup files) and 8 lab tests (gateway, between VLANs through r1, r2 learns and reaches the VLANs). 41 tests in total.
- Day 6 lesson and new glossary terms (switch, host, MAC, VLAN, access port, trunk, 802.1Q, sub-interface, gateway, router on a stick, traceroute, TTL, bridge and more).

### Changed

- Day 2's topology check includes the switch cables. `make check` (which runs `render.py --check`) now covers the `setup.sh` files too.

## [day-05] - 2026-12-18

### Added

- BGP on r1 (AS 65001) and r2 (AS 65002): `bgp: {asn: ...}` in `network.yml`; `bgp_neighbors()` in `scripts/render.py` finds each router's neighbor from the cables; the template adds `router bgp` with the loopback as router ID, one `neighbor` per cable, and the loopback announced; `bgpd` turned on in both `daemons` files.
- 4 offline tests (private ASNs, both ends of a cable run BGP with different ASNs, a /32 loopback to announce) and 6 lab tests (session Established, loopback received over BGP, eBGP route picked over OSPF). 25 tests in total.
- Day 5 lesson and new glossary terms (BGP, AS, ASN, eBGP, iBGP, neighbor, Established, prefix, AS path, administrative distance, policy).

### Changed

- r1 and r2 now reach each other's loopbacks over the BGP route (distance 20); OSPF's route (110) stays as a backup.
- `test_route_to_loopback_comes_from_ospf` (Day 4) checks that OSPF has a route, not that OSPF's route is the one in use.

## [day-04] - 2026-12-17

### Added

- OSPF on r1 and r2: `ospf_area: 0` in `network.yml`; the template adds `ip ospf area`, point-to-point cables and `router ospf` with the loopback as router ID; `ospfd` turned on in both `daemons` files.
- 2 offline tests (areas are whole numbers; both ends of a cable share an area) and 6 lab tests (neighbor Full, loopback routes come from OSPF, loopback-to-loopback ping). 15 tests in total.
- `vtysh_json()` test helper that reads FRR's JSON output.
- Day 4 lesson and new glossary terms (route, routing table, OSPF, router ID, neighbor, Full, area, JSON and more).

### Changed

- r1 and r2 can now reach each other's loopbacks (`1.1.1.1`, `2.2.2.2`), learned by OSPF.

## [day-03] - 2026-12-16

### Added

- `.github/workflows/ci.yml`: GitHub Actions CI on every pull request, every push to `main`, and on demand.
  Job `check` runs `make check` (about 10 seconds); job `lab` (needs `check`) installs Containerlab, runs
  `make up`, `make test` and always `make down` (under a minute).
- README: CI badge and a "Read the green check or the red X" section.
- Day 3 lesson and new glossary terms (workflow, trigger, runner, job, step, action, needs, status check, badge, log).

## [day-02] - 2026-12-15

### Added

- `network.yml`: one plan file with every router's loopback, interfaces and links.
- `templates/frr.conf.j2` and `scripts/render.py` (PyYAML + Jinja2): generate each `frr.conf` from the plan; `--check` mode fails when configs drift.
- 5 offline plan tests: valid IPs, no duplicates, link ends on one subnet, plan matches lab topology, configs match plan.
- `make render` and `make check`; `make up` renders first. `pytest.ini` with a `lab` marker.
- Day 2 lesson and new glossary terms.

### Changed

- Router configs are now generated (adds a 2-line "Generated" header; addresses unchanged).
- Ping test builds its checks from the plan's links instead of a typed list.

## [day-01] - 2026-12-15

### Added

- Two-router lab (`r1`, `r2`) with Containerlab and FRRouting 8.4.1, connected `r1:eth1` to `r2:eth1`.
- Router configs: link `10.0.12.0/24` (r1 `.1`, r2 `.2`), loopbacks `1.1.1.1` and `2.2.2.2`.
- Ping test in both directions with pytest (`tests/test_day01_ping.py`).
- `Makefile` with `make up`, `make test`, `make down`.
- Setup guide for Windows (WSL2), Linux and GitHub Codespaces.
- Day 1 lesson and glossary.

### Fixed

- Ping test now waits up to about 30 seconds for the link, so it doesn't fail on slow starts (seen on GitHub's runner).
