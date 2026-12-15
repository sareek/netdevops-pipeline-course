# Network CI/CD Course: test every network change before it goes live

A free, hands-on course that builds a small **network automation pipeline** one day at a time.
You start with two practice routers and end with a GitHub repo that **automatically tests every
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
| 2 | A "plan" file (YAML) that sets the routers' IP addresses, turned into router configs automatically | coming next |
| 3 | GitHub runs the tests on every proposed change (CI) | coming soon |
| 4 | OSPF routing between the routers, with tests | coming soon |
| 5 | BGP between the routers, with tests | coming soon |
| 6 | VLANs, with tests | coming soon |
| 7 | Network diagram and a finished guide | coming soon |
| 8 | Demo: a bad change gets blocked automatically | coming soon |

---

## How to use it

### Start the lab and run the tests (on your computer)

After [setup](docs/setup.md), from the repo folder:

```bash
make up      # start the 2 practice routers (about 20 seconds)
make test    # run the tests
make down    # stop and delete the routers when you're done
```

A good test run ends like this:

```text
tests/test_day01_ping.py::test_ping[r1-10.0.12.2] PASSED
tests/test_day01_ping.py::test_ping[r2-10.0.12.1] PASSED
============================== 2 passed in 4.2s ===============================
```

`PASSED` means r1 could reach r2 and r2 could reach r1. A `FAILED` line tells you which
router couldn't reach which address.

### Propose a change (the pull request way)

This is how every change gets into the repo, including the course's own daily work:

1. Make a **branch**, a separate copy of the code to work on: `git switch -c my-change`
2. Edit a file, for example change an IP address.
3. Save the change in Git: `git add .` then `git commit -m "Change r2 address"`
4. Send it to GitHub: `git push -u origin my-change`
5. On GitHub, click **Compare & pull request**, then **Create pull request**.
6. From Day 3 on, GitHub tests the change by itself and shows a green check (safe to merge)
   or a red X (something broke, with the reason). Until then you run `make test` yourself.
7. If it's green, click **Merge pull request**.

---

## What's in the repo

```text
lab/topology.clab.yml     the practice network: which routers exist and how they're cabled
lab/configs/r1/frr.conf   router r1's settings (IP addresses)
lab/configs/r2/frr.conf   router r2's settings
lab/configs/*/daemons     which routing programs start inside each router
tests/                    the automatic checks (Python + pytest)
docs/setup.md             install guide, from zero
docs/lessons/             one lesson per day
docs/glossary.md          every term in plain English
Makefile                  short commands: make up, make test, make down
PLAN.md                   where the course is and what comes next
CHANGELOG.md              what changed on each day
```

## Tools used (all free)

- [Containerlab](https://containerlab.dev): builds practice networks out of containers.
- [FRRouting (FRR)](https://frrouting.org): a free router that speaks OSPF and BGP, like the routers in real networks.
- [Docker](https://www.docker.com): runs each router as a container.
- [Python](https://www.python.org) and [pytest](https://pytest.org): write and run the tests.
- [GitHub Actions](https://docs.github.com/actions) (from Day 3): runs the tests for you on every change.
