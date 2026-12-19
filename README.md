# Network CI/CD Course: test every network change before it goes live

[![CI](https://github.com/sareek/netdevops-pipeline-course/actions/workflows/ci.yml/badge.svg)](https://github.com/sareek/netdevops-pipeline-course/actions/workflows/ci.yml)

A free, hands-on course that builds a small **network automation pipeline** one day at a time.
You start with two practice routers, add a switch, computers and VLANs, and end with a GitHub repo that **automatically tests every
network change and blocks the bad ones**, the way network teams at large companies work.

No experience needed. Every term is explained the first time it shows up, and the
[glossary](docs/glossary.md) has them all in one place.

---

## The problem this solves

Most network outages are caused by a person changing a router by hand.
Example: at 2 AM an engineer types `10.0.12.20` instead of `10.0.12.2`, and 500 people lose internet.

This course builds the fix, step by step:

1. You describe the network you want in a simple text file.
2. A computer builds practice routers and tries your change on them first.
3. Tests check the result (can router A reach router B? is BGP up?).
4. Only if every test passes can the change go in.

---

## How to follow the course

1. **Set up once:** follow [docs/setup.md](docs/setup.md) (about 30 minutes, free).
2. **Do one day at a time:** open the lesson for that day in [docs/lessons](docs/lessons).
   Each lesson has the same parts:
   - **Goal:** what works at the end of the day.
   - **New words:** the ideas you need, in plain English.
   - **Steps:** every command, what it does, and the output you should see.
   - **If something fails:** the common problems and fixes.
   - **Try it yourself:** break something on purpose and watch the test catch it.
   - **Check questions:** a few questions with answers, to see if it stuck.
   - **How this day was saved in Git:** the branch, commits and pull request, so you can copy the workflow.
3. **Compare with the real history:** every day is one branch (`day-01`, `day-02`, ...) merged
   through one pull request, and the branch is kept as a snapshot. To see the repo exactly as it was
   after a day, run `git checkout day-01`. Run `git checkout main` to come back.

### Course map

| Day | What you build | Lesson |
|-----|----------------|--------|
| 1 | Two practice routers connected by one cable, and a test that they can ping each other | [Day 1](docs/lessons/day-01.md) |
| 2 | A "plan" file (YAML) that sets the routers' IP addresses, turned into router configs automatically | [Day 2](docs/lessons/day-02.md) |
| 3 | GitHub runs the tests on every proposed change (CI) | [Day 3](docs/lessons/day-03.md) |
| 4 | OSPF routing between the routers, with tests | [Day 4](docs/lessons/day-04.md) |
| 5 | BGP between the routers, with tests | [Day 5](docs/lessons/day-05.md) |
| 6 | A switch, two hosts and VLANs, with tests | [Day 6](docs/lessons/day-06.md) |
| 7 | Network diagram and a finished guide | coming next |
| 8 | Demo: a bad change gets blocked automatically | coming soon |

---

## How to use it

### Start the lab and run the tests (on your computer)

After [setup](docs/setup.md), from the repo folder:

To change the network, edit **`network.yml`** (the plan). Never edit `lab/configs/*/frr.conf` by
hand: those files are generated from the plan.

```bash
make render  # write the router configs from network.yml
make check   # fast checks of the plan, no routers needed (about 1 second)
make up      # render, then start the lab: 2 routers, a switch and 2 hosts (about 20 seconds)
make test    # run every test: plan checks, pings, OSPF, BGP and VLAN checks
make down    # stop and delete the lab when you're done
```

A good `make test` run ends like this:

```text
tests/test_day01_ping.py::test_ping[r1-10.0.12.2] PASSED
tests/test_day01_ping.py::test_ping[r2-10.0.12.1] PASSED
tests/test_day02_plan.py::test_every_ip_is_valid PASSED
...
tests/test_day04_ospf.py::test_ospf_neighbor_is_full[r1-2.2.2.2] PASSED
...
tests/test_day05_bgp.py::test_bgp_session_is_established[r1-10.0.12.2-r2] PASSED
...
tests/test_day06_vlans.py::test_host_reaches_its_gateway[h10] PASSED
...
============================= 41 passed in 24.23s ==============================
```

`PASSED` means that check is fine. A `FAILED` line tells you what's wrong, for example
"r1 cannot reach 10.0.12.2", "r2:eth1 is in 10.0.13.0/24 ... they must share one subnet" or
"r1 has no Full OSPF neighbor 2.2.2.2" or
"r1 and r2 both use ASN 65001" or
"h20 (10.0.20.10/24) is plugged into a VLAN 10 port, but VLAN 10 is 10.0.10.0/24".

### Propose a change (the pull request way)

This is how every change gets into the repo, including the course's own daily work:

1. Make a **branch**, a separate copy of the code to work on: `git switch -c my-change`
2. Edit a file, for example change an IP address in `network.yml`, then run `make render` and `make check`.
3. Save the change in Git: `git add .` then `git commit -m "Change r2 address"`
4. Send it to GitHub: `git push -u origin my-change`
5. On GitHub, click **Compare & pull request**, then **Create pull request**.
6. GitHub tests the change by itself (see [Read the green check or the red X](#read-the-green-check-or-the-red-x)).
7. If it's green, click **Merge pull request**. If it's red, fix the branch and push again:
   GitHub tests the new commit by itself.


### Read the green check or the red X

Every pull request runs the **CI** workflow (`.github/workflows/ci.yml`) on GitHub's machines, for free.
At the bottom of the pull request you'll see two lines:

```text
✓ CI / Check the plan (no routers)            Successful in 10s
✓ CI / Start the routers and test them        Successful in 41s
```

- **Check the plan** runs `make check`: the plan tests, no routers. About 10 seconds.
- **Start the routers and test them** runs `make up`, `make test`, `make down`. Under a minute.
  It only starts if the first line passed.

A broken change looks like this instead:

```text
✗ CI / Check the plan (no routers)            Failing after 10s
○ CI / Start the routers and test them        Skipped
```

Click **Details** next to the red line, then the red step, to read the reason, for example
`r1:eth1 is in 10.0.12.0/24 but r2:eth1 is in 10.0.13.0/24`. The badge at the top of this page
shows whether `main` itself is green right now.

---

## What's in the repo

```text
network.yml               THE PLAN: routers (addresses, OSPF, BGP), VLANs, hosts, the switch and the links. Edit this one.
templates/frr.conf.j2     router config with blanks, filled in from the plan
templates/*-setup.sh.j2   Linux setup for the switch, hosts and VLAN ports (Day 6)
scripts/render.py         fills the templates and writes lab/configs/<box>/frr.conf and setup.sh
lab/topology.clab.yml     the practice network: which boxes exist and how they're cabled
lab/configs/r1/frr.conf   router r1's settings (generated from the plan)
lab/configs/r2/frr.conf   router r2's settings (generated from the plan)
lab/configs/*/daemons     which routing programs start inside each router
lab/configs/*/setup.sh    Linux commands each box runs at start (generated from the plan)
tests/                    the automatic checks (Python + pytest)
pytest.ini                pytest settings (the "lab" label for tests that need routers)
docs/setup.md             install guide, from zero
docs/lessons/             one lesson per day
docs/glossary.md          every term in plain English
Makefile                  short commands: make render, check, up, test, down
.github/workflows/ci.yml  CI: what GitHub runs on every pull request
PLAN.md                   where the course is and what comes next
CHANGELOG.md              what changed on each day
```

## Tools used (all free)

- [Containerlab](https://containerlab.dev): builds practice networks out of containers.
- [FRRouting (FRR)](https://frrouting.org): a free router that speaks OSPF and BGP, like the routers in real networks.
- [Docker](https://www.docker.com): runs each router as a container.
- [Python](https://www.python.org) and [pytest](https://pytest.org): write and run the tests.
- [PyYAML](https://pyyaml.org) and [Jinja2](https://jinja.palletsprojects.com) (from Day 2): read the plan and fill in config templates.
- [GitHub Actions](https://docs.github.com/actions) (from Day 3): runs the tests for you on every change.
