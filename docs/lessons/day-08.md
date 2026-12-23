# Day 8: Watch the pipeline block a bad change

**Time:** about 45 minutes · **Before you start:** finish [Day 7](day-07.md)

## Goal

By the end of today:

- You've seen two realistic mistakes go through a pull request, and seen exactly how the pipeline stops each one:
  - [Demo 1](https://github.com/sareek/netdevops-pipeline-course/pull/10): a typo in the plan, caught in seconds, then fixed on the same branch until it turned green.
  - [Demo 2](https://github.com/sareek/netdevops-pipeline-course/pull/11): a change every plan check accepts, caught only by testing on running routers. It stays red on purpose.
- You can read a red X: find the failing job, the failing step, and the `FAILED` line that says why.
- Failing BGP tests now also say the **likely cause** when they can tell.
- You know how to make GitHub **refuse to merge** anything that isn't green (branch protection).
- The course is complete.

## Why this matters

Everything so far was building the pipeline. Today is what it's *for*: the day someone proposes a bad change.

That someone is usually a good engineer having a normal day. Demo 1 is a typo, the kind behind many real outages.
Demo 2 is worse, because it looks like an improvement: "keep the safety feature switched on". A reviewer reading the
diff would probably approve it. Only running it on real routers shows that it stops BGP from sharing any routes.

That's the whole idea of network CI: don't trust a change because it looks right. Try it, test it, and let the
result decide.

## New words

- **Red X / green check:** GitHub's mark on a commit or pull request: a check failed, or every check passed.
- **Failure message:** the text after `AssertionError:` in a test's output. Good ones say what's wrong and where.
- **Root cause:** the real reason something failed, as opposed to what you first notice. "r2 can't reach h10" is what you notice; "FRR discards routes without a policy" is the root cause.
- **Fix forward:** fix a mistake with a new commit on the same branch, instead of starting over. CI tests the new commit by itself.
- **Hardening:** changes that make a system safer, like turning on a safety check. Good in principle, still needs testing.
- **Route policy (route-map):** rules for which routes a router accepts from, or sends to, a neighbor.
- **Branch protection:** repo settings that put rules on a branch, for example "only merge through a pull request whose checks are green".
- **Required status check:** a check that must pass before GitHub lets anyone merge.
- **Base branch:** the branch a pull request wants to merge into. The demos use `day-08`, so they can never change `main`.

All terms are also in the [glossary](../glossary.md).

## What's new in the files

| File | What changed |
|------|--------------|
| `tests/conftest.py` | New `bgp_hint()`: reads `show bgp summary json` and, if a BGP session is up but FRR is discarding routes for lack of a policy, returns a sentence that says so. |
| `tests/test_day05_bgp.py`, `tests/test_day06_vlans.py` | BGP failures add that sentence to their message. |
| `README.md` | Course complete: links to the two demos and what to try next. |
| `docs/lessons/day-08.md`, `docs/glossary.md`, `CHANGELOG.md`, `PLAN.md` | This lesson and the usual updates. |

No network change, so the suite stays at **45** tests.

## Steps

### 1. Get today's code

```bash
git fetch
git switch day-08     # the repo exactly as it was at the end of Day 8
```

### 2. Demo 1: a typo, caught and fixed

Open [Demo 1](https://github.com/sareek/netdevops-pipeline-course/pull/10) and click the **Commits** tab. It adds a host,
h11, to VLAN 10, in 2 commits:

```text
✗  feat(plan): add host h11 in VLAN 10
✓  fix(plan): give h11 a VLAN 10 address, 10.0.10.11
```

The first commit gave h11 the address `10.0.20.11`, a VLAN 20 address, on a VLAN 10 port. Click its red X, then
**Details** next to **Check the plan (no routers)**. Open the red step, **Fast checks of the plan (make check)**:

```text
E           AssertionError: h11 (10.0.20.11/24) is plugged into a VLAN 10 port, but VLAN 10 is 10.0.10.0/24: wrong port, or wrong address, so h11 couldn't talk to anything in that VLAN
FAILED tests/test_day06_vlans_plan.py::test_every_host_ip_is_inside_its_vlans_subnet
```

And the other job shows **Skipped**: no routers were started for a plan that's already wrong.

The second commit fixed the address in the plan and the diagram. Nothing else was done: no rerun button, no new pull
request. GitHub tested the new commit by itself, and both jobs went green. The lab job started 6 boxes this time,
and its test list had grown with no test code changed:

```text
tests/test_day06_vlans.py::test_host_reaches_its_gateway[h11] PASSED
tests/test_day06_vlans.py::test_other_vlan_is_reached_through_the_gateway[h20-h11] PASSED
tests/test_day06_vlans.py::test_other_vlan_is_reached_through_the_gateway[h11-h20] PASSED
...
============================= 49 passed in 26.72s ==============================
```

49 instead of 45: h11's gateway, h11 to h20 and back, and r2 to h11.

This is the everyday loop: push, read the red X, fix forward, push again.

### 3. Demo 2: a change only the lab can catch

Open [Demo 2](https://github.com/sareek/netdevops-pipeline-course/pull/11) and click **Files changed**. It deletes 3 lines
from the router template, the comment and `no bgp ebgp-requires-policy`, and regenerates both configs.

Now look at the checks at the bottom of the pull request:

```text
✓ CI / Check the plan (no routers)            Successful
✗ CI / Start the routers and test them        Failing
```

The plan check passed: the plan is valid and the generated files match it. There's nothing wrong to see in a file.
The lab job failed. Open it, then the step **Run every test (make test)**, and scroll to the end:

```text
FAILED tests/test_day05_bgp.py::test_bgp_receives_loopback[r1-2.2.2.2] - AssertionError: r1 has not received 2.2.2.2/32 over BGP after about 60 seconds. Likely cause: r1's BGP session with 10.0.12.2 is up, but FRR discards every route because no policy is set (peerState 'Policy'). The template needs 'no bgp ebgp-requires-policy' or a route-map (see the Day 5 lesson).
FAILED tests/test_day05_bgp.py::test_bgp_receives_loopback[r2-1.1.1.1] - ...
FAILED tests/test_day05_bgp.py::test_bgp_route_wins_over_ospf[r1-2.2.2.2] - AssertionError: r1 should use the eBGP route to 2.2.2.2/32 (distance 20), but uses: ('ospf', 110). Likely cause: ...
FAILED tests/test_day05_bgp.py::test_bgp_route_wins_over_ospf[r2-1.1.1.1] - ...
FAILED tests/test_day06_vlans.py::test_r2_learns_each_vlan_over_bgp[10] - AssertionError: r2 should learn VLAN 10's subnet 10.0.10.0/24 from r1 over BGP, but found: no route at all. Likely cause: ...
FAILED tests/test_day06_vlans.py::test_r2_learns_each_vlan_over_bgp[20] - ...
FAILED tests/test_day06_vlans.py::test_r2_reaches_each_host[h10] - AssertionError: r2 cannot reach h10 (10.0.10.10)
FAILED tests/test_day06_vlans.py::test_r2_reaches_each_host[h20] - AssertionError: r2 cannot reach h20 (10.0.20.10)
=================== 8 failed, 37 passed in 582.78s (0:09:42) ===================
```

8 failed, 37 passed. The job took almost 10 minutes, because each failing test waits its full 60 seconds before it
gives up (Day 1's wait loop). A slow red is still far cheaper than a broken network.

Read one message all the way to the end: after what's wrong ("has not received 2.2.2.2/32 over BGP"), it says the
likely cause ("FRR discards every route because no policy is set") and where to read more. That second part is
today's code change, `bgp_hint()`. It reads the same field you'd look at by hand, `peerState` in
`show bgp summary json`, which is `OK` normally and `Policy` here.

Notice what *didn't* fail: the pings, OSPF, and the hosts reaching each other through r1. OSPF still carries
the loopbacks, so a quick manual "can I ping it?" would have said everything is fine. Only r2 has a real problem: it
learned the VLANs from r1 over BGP, and now it can't reach h10 or h20. The tests cover what a quick manual check misses.

### 4. Try Demo 2 on your own lab (optional)

```bash
git fetch
git switch demo/bgp-policy
make up
docker exec clab-netlab-r1 vtysh -c "show bgp summary"
```

```text
Neighbor        V         AS   MsgRcvd   MsgSent   TblVer  InQ OutQ  Up/Down State/PfxRcd   PfxSnt Desc
10.0.12.2       4      65002         3         4        0    0    0 00:00:18     (Policy) (Policy) r2
```

That's the same `(Policy)` you saw in Day 5's break-it exercise, now caught automatically. `make down`, then
`git switch day-08` to come back.

### 5. Make GitHub refuse red changes (branch protection)

Right now a red pull request still has a working **Merge** button: GitHub shows the red X, but lets you merge anyway.
Branch protection turns the checks into a rule. It's a setting of the repo, so only the owner can do it:

1. On the repo page, click **Settings**, then **Branches** in the left menu.
2. Click **Add classic branch protection rule**. In **Branch name pattern**, type `main`.
3. Tick **Require a pull request before merging**. If **Require approvals** is ticked under it, untick it when you're
   the only person on the repo, or nobody will be able to approve your own pull requests.
4. Tick **Require status checks to pass before merging**. In the search box, add both checks:
   `Check the plan (no routers)` and `Start the routers and test them`.
5. Click **Create** at the bottom.

From then on, a pull request like Demo 2 shows "Merging is blocked", and `main` only ever gets changes that passed
every test. That's the last piece: the pipeline doesn't just warn, it decides.

## Try it yourself: break it on purpose

1. **Make your own Demo 1.** On a new branch, change r2's `eth1` to `10.0.13.2/24` in `network.yml`, `make render`,
   commit, push and open a pull request. Predict which job fails and what the message says before you look.
   (Answer: **Check the plan** fails with "r1:eth1 is in 10.0.12.0/24 but r2:eth1 is in 10.0.13.0/24", from Day 2. The lab is skipped.)
2. **Fix it forward.** Change it back in a second commit on the same branch and push. Watch the same pull request turn green.
3. **Do Demo 2 the right way (extra challenge).** Keep the safety net on, but give BGP a policy so routes are allowed
   on purpose. In `templates/frr.conf.j2`, delete the `no bgp ebgp-requires-policy` line (and the comment above it).
   Add a route-map right after `{% if router.bgp is defined %}`, before `router bgp`:

   ```text
   route-map ALLOW-ALL permit 10
   !
   ```

   and inside `address-family ipv4 unicast`, after `network {{ router.loopback }}`:

   ```text
   {% for neighbor in bgp_neighbors %}
     neighbor {{ neighbor.ip }} route-map ALLOW-ALL in
     neighbor {{ neighbor.ip }} route-map ALLOW-ALL out
   {% endfor %}
   ```

   `make up`, then `docker exec clab-netlab-r1 vtysh -c "show bgp summary"`: `State/PfxRcd` shows a number again
   instead of `(Policy)`, and `make test` passes, with the safety net on. (A real policy would allow only the routes you
   expect, not all of them. That's a good next project.)

Close any practice pull requests when you're done, and `git switch day-08`.

## Check questions

1. In Demo 1, why was the lab job skipped?
2. In Demo 2, why did every plan check pass?
3. In Demo 2, the pings and OSPF tests passed. Why didn't they notice the problem?
4. What does "fix forward" mean, and what did GitHub do when the fix was pushed?
5. Why are the demo pull requests aimed at `day-08` instead of `main`?
6. Without branch protection, what stops someone from merging Demo 2?

<details>
<summary>Answers</summary>

1. The lab job `needs: check` (Day 3). The plan was already wrong, so starting routers would only waste time.
2. Nothing in the plan was wrong, and the configs were regenerated, so they matched the plan. The problem only shows
   when FRR runs the config.
3. OSPF still carries the loopbacks between r1 and r2, so pings worked. What broke was BGP, and the routes only BGP
   carries: r2's routes to the VLANs.
4. Fixing a mistake with a new commit on the same branch. GitHub tested the new commit by itself, on the same pull
   request, and the checks went green.
5. So they can never change `main` by accident. They're demos to look at, not changes to keep.
6. Nothing but people reading the red X. GitHub shows it, but still lets you click **Merge**. Branch protection makes
   it a rule.

</details>

## How Day 8 was saved in Git

Branch `day-08` and one pull request, plus the two demo branches:

```text
day-08:
  test: say the likely cause when BGP routes don't arrive
  docs: add Day 8 lesson, finish the README and update glossary, CHANGELOG and PLAN

demo/add-h11 (Demo 1, aimed at day-08):
  feat(plan): add host h11 in VLAN 10                      ✗ caught by the plan check
  fix(plan): give h11 a VLAN 10 address, 10.0.10.11        ✓

demo/bgp-policy (Demo 2, aimed at day-08):
  security: keep FRR's eBGP safety net switched on         ✗ caught by the lab tests
```

**Homework:** after Day 8 is merged, tag it, and the whole course:
`git tag -a day-08-done -m "Day 8: demo"`, `git tag -a v1.0 -m "Course complete"`, then `git push origin --tags`.

## The course is complete

In 8 days you built, from nothing:

| Day | You built |
|-----|-----------|
| 1 | A practice lab of routers on your laptop, and a first automatic test |
| 2 | One plan file that generates every config |
| 3 | GitHub testing every proposed change |
| 4 | OSPF, tested |
| 5 | BGP between two networks, tested |
| 6 | A switch, hosts and VLANs, tested |
| 7 | A diagram, a guide, and docs that are tested too |
| 8 | Proof that it works: bad changes get stopped |

That's the same shape as the pipelines network teams run in production, just smaller: a source of truth, generated
configs, a test lab, automatic tests, and pull requests as the only way in.

Ideas for what to build next, each one a good "Day 9":

- **More routers:** add r3 in a third AS, so BGP has a real path to choose. The tests should grow by themselves.
- **A real route policy:** allow only the routes you expect from each neighbor, and test that an unexpected one is refused.
- **IPv6:** give every port an IPv6 address next to IPv4, and test both.
- **A firewall rule between the VLANs:** let h10 reach h20 on one port only, and test that the rest is blocked.
- **Ansible or Nornir:** push the generated configs to real devices, with the same tests run against them afterwards.
