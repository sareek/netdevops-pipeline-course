# Day 4: The routers learn the way by themselves (OSPF)

**Time:** about 60 minutes · **Before you start:** finish [Day 3](day-03.md)

## Goal

By the end of today:

- r1 and r2 run **OSPF**, a routing protocol, and become **OSPF neighbors**.
- Each router learns the other's loopback (`1.1.1.1` and `2.2.2.2`) **by itself**. You don't type any route.
- 8 new tests check it: 2 on the plan (offline, about 1 second) and 6 on the running routers.
- The whole suite grows from 7 tests to **15**, and CI runs all of them on the Day 4 pull request.

```text
        r1 (1.1.1.1)  ── eth1 10.0.12.0/24 eth1 ──  r2 (2.2.2.2)
        "I have 1.1.1.1"  ───── OSPF hello ─────►
                          ◄──── OSPF hello ─────  "I have 2.2.2.2"
        route to 2.2.2.2 via 10.0.12.2          route to 1.1.1.1 via 10.0.12.1
```

## Why this matters

Try this on `main` from Day 3 (lab up): ping from r1's loopback to r2's loopback.

```bash
docker exec clab-netlab-r1 ping -c 2 -W 1 -I 1.1.1.1 2.2.2.2
```

```text
ping: sendto: Network unreachable
```

"Network unreachable" means r1 has no idea where `2.2.2.2` is, so it doesn't even try. r1 can reach `10.0.12.2`, because that address is on the cable r1 is plugged into. But `2.2.2.2` lives
*inside* r2, and nobody ever told r1 where it is. A router only sends traffic to places in its
**routing table**.

You could type the route by hand on every router (a **static route**). With 2 routers that's 2 lines.
With 50 routers and 50 loopbacks it's 2,450 lines, and one cable change means editing many of them.

**OSPF** does it for you: every router tells its neighbors what it has, they all build the same map of
the network, and each one works out the best path to everything. Add a router, and the others learn it
within seconds.

## New words

- **Route:** one line in a router's table: "to reach `2.2.2.2/32`, send to `10.0.12.2` out of `eth1`".
- **Routing table:** the router's list of routes. See it with `show ip route`.
- **Connected route:** a route the router knows because it's plugged into that subnet. Day 1's ping used one.
- **Static route:** a route a person types by hand.
- **Routing protocol:** routers talking to each other to share routes automatically. OSPF and BGP are two.
- **OSPF (Open Shortest Path First):** a routing protocol used inside one company's network.
- **Router ID:** the name a router uses in OSPF, written like an IP address. We use the loopback: r1 is `1.1.1.1`.
- **Hello:** a small "I'm here" message OSPF sends out of each port every 10 seconds to find neighbors.
- **Neighbor:** a router on the other end of a cable that also runs OSPF and agrees on the settings.
- **Full:** the neighbor state that means "we've swapped our maps". Anything else means not ready, or broken.
- **Area:** a group of routers that share one map. Area `0` is the main one. Both ends of a cable must be in
  the same area, or they ignore each other.
- **Point-to-point:** tells OSPF that a cable has exactly 2 routers on it, so it can skip an election and
  become Full faster.
- **JSON:** a text format computers read easily, `{"label": "value"}`. FRR can print any `show` command as JSON.

All terms are also in the [glossary](../glossary.md).

## What's new in the files

| File | What changed |
|------|--------------|
| `network.yml` | Each router has `ospf_area: 0`. That one line turns OSPF on for the router. |
| `templates/frr.conf.j2` | If a router has `ospf_area`, adds `ip ospf area` to each port and the loopback, and a `router ospf` block with the router ID. |
| `lab/configs/*/frr.conf` | Regenerated with `make render`. |
| `lab/configs/*/daemons` | `ospfd=yes`: start FRR's OSPF program. |
| `tests/conftest.py` | New `vtysh_json()` helper: runs a `show ... json` command and gives the test Python data. |
| `tests/test_day04_ospf_plan.py` | 2 offline tests: areas are whole numbers, both ends of a cable are in the same area. |
| `tests/test_day04_ospf.py` | 6 lab tests: neighbor is Full, route to each loopback comes from OSPF, loopback-to-loopback ping. |

The plan change is tiny:

```yaml
r1:
  loopback: 1.1.1.1/32
  ospf_area: 0          # new
```

And the template turns it into this for r1 (`make render`, then open `lab/configs/r1/frr.conf`):

```text
interface eth1
 description link to r2
 ip address 10.0.12.1/24
 ip ospf area 0
 ip ospf network point-to-point
!
interface lo
 ip address 1.1.1.1/32
 ip ospf area 0
!
router ospf
 ospf router-id 1.1.1.1
!
```

The template uses `{% if router.ospf_area is defined %}`, so a router without `ospf_area` gets no OSPF
lines at all. The router ID comes from the loopback: `"1.1.1.1/32".split("/")[0]` gives `1.1.1.1`.

**Why `daemons` is edited by hand:** it only says which FRR programs start (`zebra`, `ospfd`, ...) and is
the same for every router. It isn't generated from the plan yet, so both copies were changed together.

## Steps

### 1. Get today's code and start the lab

```bash
git fetch                         # get the latest from GitHub
git switch day-04                 # the repo exactly as it was at the end of Day 4
make up
```

`make up` renders the new configs and starts both routers with OSPF on.

### 2. Watch OSPF find its neighbor

Wait about 10 seconds, then:

```bash
docker exec clab-netlab-r1 vtysh -c "show ip ospf neighbor"
```

Expected:

```text
Neighbor ID     Pri State           Up Time         Dead Time Address         Interface                        RXmtL RqstL DBsmL
2.2.2.2           1 Full/-          12.345s           35.123s 10.0.12.2       eth1:10.0.12.1                       0     0     0
```

Read it left to right: r1 has a neighbor called `2.2.2.2` (r2's router ID), the state is **Full**, it's
reached at `10.0.12.2` through `eth1`. `/-` means no election was needed (point-to-point).

**If this fails:** an empty list means no neighbor yet. Wait 10 more seconds (hellos go every 10 seconds).
Still empty? Run `docker exec clab-netlab-r1 vtysh -c "show ip ospf interface eth1"` and check the area
on both routers.

### 3. Look at the route OSPF learned

```bash
docker exec clab-netlab-r1 vtysh -c "show ip route"
```

Expected (the important lines):

```text
O   1.1.1.1/32 [110/0] is directly connected, lo, weight 1, 00:00:20
C>* 1.1.1.1/32 is directly connected, lo, 00:00:25
O>* 2.2.2.2/32 [110/10] via 10.0.12.2, eth1, weight 1, 00:00:15
O   10.0.12.0/24 [110/10] is directly connected, eth1, weight 1, 00:00:20
C>* 10.0.12.0/24 is directly connected, eth1, 00:00:25
```

- `C` = connected (the router is plugged into it). `O` = learned from OSPF.
- `O>* 2.2.2.2/32 ... via 10.0.12.2, eth1` is the new one: "to reach r2's loopback, send to r2's cable
  address". `>*` means it's the chosen route and is in use.
- `[110/10]`: 110 is how much the router trusts OSPF compared with other sources, 10 is the cost of the path.

### 4. The ping that failed now works

```bash
docker exec clab-netlab-r1 ping -c 3 -I 1.1.1.1 2.2.2.2
```

```text
3 packets transmitted, 3 packets received, 0% packet loss
```

### 5. Run the tests

```bash
make check   # 7 offline tests (5 from Day 2 + 2 new)
make test    # all 15
make down
```

Expected end of `make test`:

```text
tests/test_day04_ospf.py::test_ospf_neighbor_is_full[r1-2.2.2.2] PASSED
tests/test_day04_ospf.py::test_ospf_neighbor_is_full[r2-1.1.1.1] PASSED
tests/test_day04_ospf.py::test_route_to_loopback_comes_from_ospf[r1-2.2.2.2] PASSED
tests/test_day04_ospf.py::test_route_to_loopback_comes_from_ospf[r2-1.1.1.1] PASSED
tests/test_day04_ospf.py::test_ping_loopback_to_loopback[r1-2.2.2.2] PASSED
tests/test_day04_ospf.py::test_ping_loopback_to_loopback[r2-1.1.1.1] PASSED
...
============================== 15 passed in 9.64s ===============================
```

### How the lab tests read the router

A person reads `show ip ospf neighbor`. A test reads `show ip ospf neighbor json`:

```bash
docker exec clab-netlab-r1 vtysh -c "show ip ospf neighbor json"
```

```json
{
  "neighbors": {
    "2.2.2.2": [
      { "nbrState": "Full/-", "address": "10.0.12.2", "ifaceName": "eth1:10.0.12.1", ... }
    ]
  }
}
```

The test turns that into Python with `vtysh_json()` and checks one value:
`neighbors["2.2.2.2"][0]["nbrState"]` starts with `Full`. Columns in human text can move between FRR
versions; JSON labels are much less likely to. That's why automation reads JSON.

Like the Day 1 ping test, each OSPF test **waits** (every 2 seconds, up to 60) because OSPF needs a few
seconds after start-up. On a good run they pass in a few seconds; when something is truly broken, the test
fails after 60 seconds with a clear message.

## Try it yourself: break it on purpose

1. **Wrong area (the most common OSPF mistake).** In `network.yml`, set r2's `ospf_area: 0` to
   `ospf_area: 1`. Run `make render`, then `make check`:

   ```text
   AssertionError: r1 has OSPF area 0 but r2 has OSPF area 1: they're cabled together, so they'd never become OSPF neighbors
   ```

   Caught in about 1 second. Now see what the routers do with it: `make up`, wait 20 seconds, then
   `docker exec clab-netlab-r1 vtysh -c "show ip ospf neighbor"`. The list is empty: the routers ignore
   each other. `make test` (takes about 6 minutes, because each OSPF test waits its full 60 seconds) ends with:

   ```text
   AssertionError: r1 has no Full OSPF neighbor 2.2.2.2 after about 60 seconds (state now: not a neighbor at all)
   ...
   ==================== 7 failed, 8 passed in 383.50s (0:06:23) =====================
   ```

   The plan check found the problem in under 1 second; the lab took about 6 minutes to say the same thing. That's why
   `make check` runs first, and why CI skips the lab job when it fails.

2. **Push it and let CI catch it.** On a practice branch, commit the area-1 change (after `make render`) and
   open a pull request. The `check` job goes red in about 10 seconds with the message above, and the `lab`
   job is skipped.

3. **Turn OSPF off on one router.** Delete r2's `ospf_area` line, `make render`, `make check`:

   ```text
   AssertionError: r1 has OSPF area 0 but r2 has no OSPF: they're cabled together, so they'd never become OSPF neighbors
   ```

Put everything back with `git restore network.yml lab/configs` and `make down`.

**Extra challenge:** add `ip ospf cost 50` to the eth1 part of the template (right after
`ip ospf network point-to-point`), `make up`, and look at `show ip route` again. What changed in `[110/10]`?
(Answer: the cost, `[110/50]`. Undo it afterwards.)

## Check questions

1. Before Day 4, why could r1 ping `10.0.12.2` but not `2.2.2.2`?
2. What does `O>*` mean in front of a route?
3. What must both ends of a cable agree on for OSPF to become neighbors (from today's lesson)?
4. Why do the lab tests use `show ip ospf neighbor json` instead of the normal output?
5. Why do the OSPF lab tests wait up to 60 seconds before failing?
6. Which file would you change to stop running OSPF on r2, and which test would then fail?

<details>
<summary>Answers</summary>

1. `10.0.12.2` is on the cable r1 is plugged into (a connected route). `2.2.2.2` is inside r2 and r1 had
   no route to it.
2. `O` = learned from OSPF, `>` = the chosen route, `*` = installed and in use.
3. The area (and the type of cable: point-to-point on both ends, as our template sets).
4. JSON has labels a program can look up, like `nbrState`, so the test doesn't break when columns move.
5. OSPF needs a few seconds to find neighbors and swap maps after the routers start. Without waiting the
   test would fail at random (a flaky test, Day 1).
6. `network.yml` (remove r2's `ospf_area`), then `make render`.
   `test_both_ends_of_a_link_use_the_same_ospf_area` fails.

</details>

## How Day 4 was saved in Git

Branch `day-04`, small commits, one pull request:

```text
feat(plan): turn on OSPF area 0 for r1 and r2
feat(render): add OSPF to the router template
chore(lab): regenerate configs and start ospfd
test: check OSPF areas offline and neighbors, routes and loopback pings in the lab
docs: add Day 4 lesson and update README, glossary, CHANGELOG and PLAN
```

Same pattern as Day 2: the plan, the generator, then the regenerated output, each in its own commit.
CI tested the pull request by itself, and before it was opened the wrong-area break was checked on the
routers to make sure the tests really fail.

**Homework:** after Day 4 is merged, tag it:
`git tag -a day-04-done -m "Day 4: OSPF"` then `git push origin day-04-done`.

## Next: Day 5

OSPF is for routes *inside* one network. Between different networks (your company and an internet
provider, for example) the internet uses **BGP**. On Day 5, r1 and r2 pretend to be two different companies,
AS 65001 and AS 65002, and swap routes with BGP. New tests check the session is "Established" and the routes
arrive.
