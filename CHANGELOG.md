# Changelog

What changed on each day of the course, newest first.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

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
