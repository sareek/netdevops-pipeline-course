# Changelog

What changed on each day of the course, newest first.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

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
