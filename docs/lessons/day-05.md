# Day 5: Two networks swap routes with BGP

**Time:** about 60 minutes · **Before you start:** finish [Day 4](day-04.md)

## Goal

By the end of today:

- r1 and r2 pretend to be **two different networks** (two companies, or a company and its internet
  provider): r1 is **AS 65001**, r2 is **AS 65002**.
- They run **BGP** with each other, and each one announces its loopback to the other.
- OSPF stays on. Each router now learns the other's loopback **twice**, and you'll see which one it uses and why.
- 10 new tests check it: 4 on the plan (offline, about 1 second) and 6 on the running routers.
- The whole suite grows from 15 tests to **25**, and CI runs all of them on the Day 5 pull request.

```text
      AS 65001                                        AS 65002
   r1 (1.1.1.1)  ── eth1 10.0.12.0/24 eth1 ──  r2 (2.2.2.2)
        "1.1.1.1 is in AS 65001"  ── BGP ──►
                                  ◄── BGP ──  "2.2.2.2 is in AS 65002"
```

## Why this matters

OSPF (Day 4) is for routes **inside** one network, where all routers trust each other and share one map.
The internet is more than 70,000 separate networks (companies, universities, internet providers), and they
don't share maps with each other. They each say only "these addresses are mine, send that traffic to me".
The protocol they use to say it is **BGP**.

You'll meet BGP at work in two common places:

- A company connects to its internet provider, or to a cloud like AWS or Azure: BGP.
- A big data center runs BGP between its own racks, because it scales to thousands of switches.

A BGP mistake is also behind many famous outages: one wrong announcement can send traffic for a whole
company to the wrong place. That's why we test it.

## New words

- **BGP (Border Gateway Protocol):** the routing protocol *between* networks. Marked `B` in the routing table.
- **AS (Autonomous System):** one network run by one organization, like a company or an internet provider.
- **ASN (AS number):** the number that names an AS. r1 is in AS 65001, r2 in AS 65002.
- **Private ASN:** numbers 64512 to 65534 are set aside for labs and private use, like `10.x.x.x` for IP
  addresses. The public internet doesn't use them.
- **eBGP (external BGP):** BGP between two *different* ASes. That's what we build today.
- **iBGP (internal BGP):** BGP between two routers in the *same* AS. You'll see it by accident in the break-it part.
- **BGP neighbor (peer):** the router at the other end of a BGP session. You set it by hand: its IP and its ASN.
- **Session:** the connection between two BGP neighbors. It's **Established** when it's up and working.
- **Announce (advertise):** tell your neighbors "I have this address range". In FRR, the `network` command does it.
- **Prefix:** an address range with its length, like `2.2.2.2/32`. In BGP output, "PfxRcd" means prefixes received.
- **Administrative distance:** how much a router trusts each source of routes, as a number. **Lower wins.**
  Connected 0, eBGP 20, OSPF 110, iBGP 200. It's the first number in brackets: `[20/0]`.
- **Policy:** a rule that says which routes to accept from, or send to, a neighbor. We don't write any yet.

All terms are also in the [glossary](../glossary.md).

## What's new in the files

| File | What changed |
|------|--------------|
| `network.yml` | Each router has a `bgp:` section with its `asn`. That turns BGP on for the router. |
| `scripts/render.py` | New `bgp_neighbors()`: for each router, finds the BGP router at the other end of each cable, its IP on that cable and its ASN. |
| `templates/frr.conf.j2` | If a router has `bgp`, adds a `router bgp` block: router ID, one `neighbor` per cable, and the loopback announced. |
| `lab/configs/*/frr.conf` | Regenerated with `make render`. |
| `lab/configs/*/daemons` | `bgpd=yes`: start FRR's BGP program. |
| `tests/test_day05_bgp_plan.py` | 4 offline tests: ASNs are private whole numbers, both ends of a cable run BGP, with different ASNs, and every BGP router has a loopback to announce. |
| `tests/test_day05_bgp.py` | 6 lab tests: each session is Established, each router receives the other's loopback, and the BGP route wins over OSPF. |
| `tests/test_day04_ospf.py` | One Day 4 test changed a little. See [Why a Day 4 test changed](#why-a-day-4-test-changed). |

The plan change, for r1:

```yaml
r1:
  loopback: 1.1.1.1/32
  ospf_area: 0
  bgp:
    asn: 65001        # new
```

Notice what you **don't** write: who r1's neighbor is. The plan already says r1's `eth1` is cabled to
r2's `eth1`, and r2's `eth1` is `10.0.12.2`, and r2's ASN is 65002. `bgp_neighbors()` works that out, so
you can't get the neighbor's address or ASN wrong by typing it.

The template turns it into this for r1 (`make render`, then open `lab/configs/r1/frr.conf`):

```text
router bgp 65001
 bgp router-id 1.1.1.1
 no bgp ebgp-requires-policy
 neighbor 10.0.12.2 remote-as 65002
 neighbor 10.0.12.2 description r2
 !
 address-family ipv4 unicast
  network 1.1.1.1/32
 exit-address-family
!
```

Line by line:

- `router bgp 65001`: start BGP, and say "I am AS 65001".
- `bgp router-id 1.1.1.1`: the router's name in BGP, the loopback again.
- `no bgp ebgp-requires-policy`: see the next paragraph.
- `neighbor 10.0.12.2 remote-as 65002`: "talk BGP with 10.0.12.2, which is in AS 65002". The other AS
  number is different from ours, so this is **eBGP**.
- `address-family ipv4 unicast` / `network 1.1.1.1/32`: "announce my loopback to my neighbors".

**About `no bgp ebgp-requires-policy`.** Since version 7.4, FRR won't send or accept any routes over eBGP
until you write a policy for that neighbor. It's a safety net: an eBGP neighbor is another organization,
and accepting everything from it by default has caused real outages. Our lab has no policies yet, so we turn
the safety net off. On a real internet link you'd keep it on and write a policy. You'll see the net in
action in the break-it part.

## Steps

### 1. Get today's code and start the lab

```bash
git fetch                         # get the latest from GitHub
git switch day-05                 # the repo exactly as it was at the end of Day 5
make up
```

### 2. Watch the BGP session come up

Wait about 10 seconds, then:

```bash
docker exec clab-netlab-r1 vtysh -c "show bgp summary"
```

Expected:

```text
BGP router identifier 1.1.1.1, local AS number 65001 vrf-id 0
...
Neighbor        V         AS   MsgRcvd   MsgSent   TblVer  InQ OutQ  Up/Down State/PfxRcd   PfxSnt Desc
10.0.12.2       4      65002         5         5        0    0    0 00:00:07            1        2 r2
```

Read the neighbor line: r1 talks to `10.0.12.2`, which is in AS `65002`. `Up/Down 00:00:07` means the session
has been up for 7 seconds. In `State/PfxRcd`, **a number means Established**, and the number is how many
prefixes r1 received (1: r2's loopback). `PfxSnt 2` is what r1 sent.

**If this fails:** if `State/PfxRcd` shows a word instead of a number, the session isn't up:

- `Active` or `Connect`: r1 is trying to reach the neighbor and failing. Check the cable with Day 1's ping
  (`docker exec clab-netlab-r1 ping -c 2 10.0.12.2`).
- `Idle`, or a session that keeps dropping: often an ASN mismatch, where one side expects a different number. Compare `remote-as` on one
  side with `router bgp` on the other.
- `(Policy)`: the session is up, but the safety net blocks every route. See break-it number 3.

### 3. Look at the BGP table

```bash
docker exec clab-netlab-r1 vtysh -c "show bgp ipv4 unicast"
```

```text
   Network          Next Hop            Metric LocPrf Weight Path
*> 1.1.1.1/32       0.0.0.0                  0         32768 i
*> 2.2.2.2/32       10.0.12.2                0             0 65002 i
```

- `1.1.1.1/32` with next hop `0.0.0.0`: r1's own loopback, which r1 announces.
- `2.2.2.2/32` via `10.0.12.2`, **Path `65002`**: received from r2. The path is the list of ASes the route
  passed through. On the internet it can be several numbers long, and BGP prefers shorter paths.
- `*>`: valid and best.

### 4. Two routes to one place: who wins?

```bash
docker exec clab-netlab-r1 vtysh -c "show ip route"
```

Expected (the important lines):

```text
C>* 1.1.1.1/32 is directly connected, lo, 00:00:38
O   2.2.2.2/32 [110/10] via 10.0.12.2, eth1, weight 1, 00:00:28
B>* 2.2.2.2/32 [20/0] via 10.0.12.2, eth1, weight 1, 00:00:35
C>* 10.0.12.0/24 is directly connected, eth1, 00:00:38
```

r1 now knows `2.2.2.2/32` from **OSPF** (`O`, `[110/10]`) and from **BGP** (`B`, `[20/0]`).
Only the BGP line has `>*`, so BGP's route is the one in use. Why?

When two protocols offer a route to the same place, the router compares the **administrative distance**,
the first number in the brackets. Lower wins: **20 (eBGP) beats 110 (OSPF)**. The rule exists because a
route learned from another organization on purpose (eBGP) is usually what you mean to use for their addresses.

To see both side by side:

```bash
docker exec clab-netlab-r1 vtysh -c "show ip route 2.2.2.2/32"
```

```text
Routing entry for 2.2.2.2/32
  Known via "ospf", distance 110, metric 10
...
Routing entry for 2.2.2.2/32
  Known via "bgp", distance 20, metric 0, best
```

### 5. Ping still works

```bash
docker exec clab-netlab-r1 ping -c 3 -I 1.1.1.1 2.2.2.2
```

```text
3 packets transmitted, 3 packets received, 0% packet loss
```

Same result as Day 4, but this time the traffic follows the BGP route.

### 6. Run the tests

```bash
make check   # 11 offline tests (7 from before + 4 new)
make test    # all 25
make down
```

Expected end of `make test`:

```text
tests/test_day05_bgp.py::test_bgp_session_is_established[r1-10.0.12.2-r2] PASSED
tests/test_day05_bgp.py::test_bgp_session_is_established[r2-10.0.12.1-r1] PASSED
tests/test_day05_bgp.py::test_bgp_receives_loopback[r1-2.2.2.2] PASSED
tests/test_day05_bgp.py::test_bgp_receives_loopback[r2-1.1.1.1] PASSED
tests/test_day05_bgp.py::test_bgp_route_wins_over_ospf[r1-2.2.2.2] PASSED
tests/test_day05_bgp.py::test_bgp_route_wins_over_ospf[r2-1.1.1.1] PASSED
tests/test_day05_bgp_plan.py::test_asns_are_private_whole_numbers PASSED
tests/test_day05_bgp_plan.py::test_both_ends_of_a_link_run_bgp PASSED
tests/test_day05_bgp_plan.py::test_both_ends_of_a_link_use_different_asns PASSED
tests/test_day05_bgp_plan.py::test_every_bgp_router_has_a_loopback_to_announce PASSED
============================= 25 passed in 10.25s ==============================
```

### How the lab tests read the router

Same idea as Day 4: each test runs a `show ... json` command and checks one value.

| Test | Command | Value it checks |
|------|---------|-----------------|
| session is Established | `show bgp summary json` | `ipv4Unicast.peers["10.0.12.2"].state == "Established"` |
| receives loopback | `show bgp ipv4 unicast json` | `"2.2.2.2/32"` is in `routes` |
| BGP wins over OSPF | `show ip route 2.2.2.2/32 json` | the entry with `selected: true` has `protocol "bgp"` and `distance 20` |

The session test gets its list of neighbors from the same `bgp_neighbors()` function the template uses, so
adding a router to the plan adds its tests too. Every lab test waits up to 60 seconds, checking every 2.

### Why a Day 4 test changed

Day 4's `test_route_to_loopback_comes_from_ospf` read the first route in `show ip route 2.2.2.2/32 json` and
expected it to be OSPF. With BGP on, the JSON has two routes, OSPF's and BGP's, and which comes first is just
the order FRR prints them in. The test passed today by luck. A test that passes by luck is as bad as a flaky
one (Day 1), so it now checks that **an** OSPF route exists among them, and a comment says why.

This happens in real projects all the time: a new feature changes what an old test can assume. The fix is
to make the old test say exactly what it means, not to delete it.

## Try it yourself: break it on purpose

1. **The same ASN on both routers.** In `network.yml`, change r2's `asn: 65002` to `asn: 65001`.
   Run `make render`, then `make check`:

   ```text
   AssertionError: r1 and r2 both use ASN 65001: in this course each router plays its own network, so the two ends of a cable need different ASNs (eBGP)
   ```

   Caught in about 1 second. Now see what the routers do with it: `make up`, wait 20 seconds, then
   `docker exec clab-netlab-r1 vtysh -c "show ip route 2.2.2.2/32"`:

   ```text
   Routing entry for 2.2.2.2/32
     Known via "ospf", distance 110, metric 10, best
   ...
   Routing entry for 2.2.2.2/32
     Known via "bgp", distance 200, metric 0
   ```

   The session still came up, but as **iBGP** (same AS), which has distance **200**, so OSPF's 110 now wins.
   Nothing looks broken and ping still works. Only the tests notice. `make test` ends with:

   ```text
   FAILED tests/test_day05_bgp.py::test_bgp_route_wins_over_ospf[r1-2.2.2.2] - A...
   FAILED tests/test_day05_bgp.py::test_bgp_route_wins_over_ospf[r2-1.1.1.1] - A...
   FAILED tests/test_day05_bgp_plan.py::test_both_ends_of_a_link_use_different_asns
   ================== 3 failed, 22 passed in 136.35s (0:02:16) ===================
   ```

   This is the sneaky kind of mistake: the network "works", but not the way you designed it.

2. **Push it and let CI catch it.** On a practice branch, commit the same-ASN change (after `make render`)
   and open a pull request. The `check` job goes red in about 10 seconds with the message above, and the
   `lab` job is skipped.

3. **Turn the safety net back on.** With the lab up and the plan back to normal, type this on r1:

   ```bash
   docker exec clab-netlab-r1 vtysh -c "conf t" -c "router bgp 65001" -c "bgp ebgp-requires-policy" -c "end" -c "clear bgp *"
   ```

   Wait 10 seconds and run `show bgp summary` on r1:

   ```text
   Neighbor        V         AS   MsgRcvd   MsgSent   TblVer  InQ OutQ  Up/Down State/PfxRcd   PfxSnt Desc
   10.0.12.2       4      65002        15        19        0    0    0 00:00:07     (Policy) (Policy) r2
   ```

   The session is up, but `(Policy)` means nothing is sent or received. `show ip route` shows `2.2.2.2/32` only
   from OSPF again. You changed the router by hand, so the plan doesn't know: `make down` and `make up` put it
   back the way `network.yml` says. (That's the whole point of the course: the plan is the truth.)

Put everything back with `git restore network.yml lab/configs` and `make down`.

**Extra challenge:** announce the cable's subnet too. In the template, right under `network {{ router.loopback }}`,
add a line `  network 10.0.12.0/24` (two spaces in front), `make up`, and run `show bgp summary` and
`show bgp ipv4 unicast` on r1. How many prefixes does r1 receive from r2 now? And which copy of
`10.0.12.0/24` does r1 use?
(Answer: 2, so `State/PfxRcd` shows `2`. r1 uses its own: in the BGP table its own announcement is best
(`*>` with next hop `0.0.0.0`), and in `show ip route` the connected route `C>*` (distance 0) is in use.
Undo it afterwards.)

## Check questions

1. What's the main difference between where OSPF is used and where BGP is used?
2. r1 is AS 65001 and its neighbor is AS 65002. Is that eBGP or iBGP?
3. In `show bgp summary`, what does a number in the `State/PfxRcd` column mean?
4. r1 learns `2.2.2.2/32` from OSPF `[110/10]` and from BGP `[20/0]`. Which one does it use, and why?
5. Where does the template get the neighbor's IP and ASN from? You never typed them.
6. Why does FRR have `ebgp-requires-policy`, and why do we turn it off in this lab?
7. With the same ASN on both routers, ping still worked. Which test caught the mistake, and why does that matter?

<details>
<summary>Answers</summary>

1. OSPF: inside one network that shares one map. BGP: between different networks (organizations).
2. eBGP: the two AS numbers are different.
3. The session is Established, and the number is how many prefixes were received.
4. The BGP route: administrative distance 20 is lower than OSPF's 110, and lower wins.
5. From `network.yml`: `bgp_neighbors()` in `scripts/render.py` follows each cable in `links` to the router at
   the other end, and reads that router's IP on the cable and its `asn`.
6. It's a safety net so you don't accept or send every route by accident on a link to another organization.
   Our lab has no policies yet, so the net would block everything.
7. `test_both_ends_of_a_link_use_different_asns` offline, and `test_bgp_route_wins_over_ospf` in the lab. It matters
   because the network looked fine but wasn't working as designed. Only a test that checks the design notices.

</details>

## How Day 5 was saved in Git

Branch `day-05`, small commits, one pull request:

```text
feat(plan): give r1 and r2 their own BGP network numbers
feat(render): add BGP to the router template
chore(lab): regenerate configs and start bgpd
test: check BGP numbers offline and sessions, routes and route choice in the lab
docs: add Day 5 lesson and update README, glossary, CHANGELOG and PLAN
```

Same pattern as Days 2 and 4: the plan, the generator, the regenerated output, the tests, the docs. Before the
pull request was opened, the same-ASN break was tried on the routers and on GitHub, to make sure the tests
really fail.

**Homework:** after Day 5 is merged, tag it:
`git tag -a day-05-done -m "Day 5: BGP"` then `git push origin day-05-done`.

## Next: Day 6

So far there are only routers. On Day 6 a **switch** joins the lab, with computers (hosts) plugged into it,
and **VLANs** split that switch into separate groups that can't talk to each other unless a router lets them.
New tests check that hosts in the same VLAN can reach each other, and hosts in different VLANs go through the router.
