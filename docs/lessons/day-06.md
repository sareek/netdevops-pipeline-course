# Day 6: A switch, two computers and VLANs

**Time:** about 75 minutes · **Before you start:** finish [Day 5](day-05.md)

## Goal

By the end of today:

- The lab has a **switch** (`sw1`) and two **hosts** (plain computers): `h10` and `h20`.
- The switch is split into two **VLANs**: VLAN 10 "users" (`h10`) and VLAN 20 "servers" (`h20`).
  They can't talk to each other directly, as if they were on two separate switches.
- r1 is the **gateway** for both VLANs, over one cable (a **trunk**). Traffic between the VLANs goes through r1.
- r1 announces both VLAN subnets to r2 with BGP (Day 5), so r2 can reach the hosts too.
- 16 new tests: 8 on the plan (offline) and 8 on the running lab. The suite grows from 25 tests to **41**.

```text
   r1 (eth1) 10.0.12.1 ---------------- 10.0.12.2 (eth1) r2
   (eth2) trunk: VLAN 10 + VLAN 20, tagged
     |      r1's VLAN ports: eth2.10 = 10.0.10.1   eth2.20 = 10.0.20.1
     |
   (eth1) sw1 (eth2) ---- h10  10.0.10.10   VLAN 10 "users"
              (eth3) ---- h20  10.0.20.10   VLAN 20 "servers"
```

## Why this matters

Until today the lab had only routers. Real networks are mostly **switches**, with computers, printers,
servers and phones plugged into them. In a data center, most racks have a switch at the top.

Without VLANs, everything plugged into a switch is in one big group: every computer hears every other
computer's "who has this address?" messages (broadcasts), and nothing keeps the guest Wi-Fi away from the
payroll server. **VLANs** split one switch into separate groups, in software. No new hardware, no new cables.
Traffic between groups has to go through a router, where you can control it.

You'll see VLANs at work all the time: a cross-connect request can say something like "port 12, VLAN 300",
and "the server can't reach anything" is very often a port in the wrong VLAN. Today's tests catch exactly that.

## New words

- **Switch:** a box that connects computers in one network. It sends each frame only to the port where the
  destination is, using MAC addresses. Routers connect *different* networks; switches connect *one*.
- **Host:** any computer at the edge of the network: a laptop, a server, a printer.
- **MAC address:** the hardware address of a port, like `aa:c1:ab:4c:76:58`. Switches work with these, routers with IPs.
- **Frame:** one message on a cable, with source and destination MAC addresses.
- **Broadcast:** a frame sent to everyone in the network, for example "who has 10.0.10.1?".
- **VLAN (Virtual LAN):** a separate group inside a switch, with a number from 1 to 4094. Ports in different VLANs
  can't talk to each other directly.
- **Access port:** a switch port in one VLAN, for a host. The host doesn't know about VLANs at all.
- **Trunk:** a switch port that carries several VLANs on one cable. Each frame gets a small **tag** with its VLAN number.
- **802.1Q (dot1q):** the standard for those VLAN tags.
- **Sub-interface:** a virtual port on top of a real one, for one VLAN, like `eth2.10` (VLAN 10 on `eth2`).
- **Gateway (default gateway):** the router address a host sends everything to that isn't in its own subnet.
- **Router on a stick:** one router port (a trunk) with one sub-interface per VLAN, routing between them. That's our r1.
- **traceroute:** a command that lists each router on the way to an address.
- **Bridge:** Linux's built-in switch. `sw1` is a Linux bridge with `vlan_filtering` turned on.

All terms are also in the [glossary](../glossary.md).

## What's new in the files

| File | What changed |
|------|--------------|
| `network.yml` | New sections `vlans` (number, name, gateway), `hosts` (address) and `switches` (what's plugged into each port, `access` or `trunk`). |
| `scripts/render.py` | Works out r1's VLAN ports from the trunk, each host's VLAN from its switch port, and writes a `setup.sh` for r1, sw1, h10 and h20. |
| `templates/frr.conf.j2` | r1 gets `interface eth2.10` / `eth2.20` with the gateway addresses, and announces both VLAN subnets in BGP. |
| `templates/router-setup.sh.j2`, `switch-setup.sh.j2`, `host-setup.sh.j2` | New: the Linux commands that build the VLAN ports, the switch and the hosts' addresses. |
| `lab/topology.clab.yml` | 3 new boxes (sw1, h10, h20) and 3 new cables. Each box runs its `setup.sh` at start (`exec`). |
| `lab/configs/*` | Regenerated with `make render`: r1's `frr.conf`, and the new `setup.sh` files. |
| `tests/test_day06_vlans_plan.py` | 8 offline tests (VLAN numbers, subnets, ports, host addresses, setup files). |
| `tests/test_day06_vlans.py` | 8 lab tests (gateway, between VLANs through r1, r2 learns and reaches the VLANs). |
| `tests/test_day02_plan.py` | The topology check now includes the switch cables. |
| `tests/conftest.py` | New `node` helper: like `router`, for any box. |

### The plan

```yaml
vlans:
  10:
    name: users
    gateway: 10.0.10.1/24
  20:
    name: servers
    gateway: 10.0.20.1/24

hosts:
  h10:
    ip: 10.0.10.10/24
  h20:
    ip: 10.0.20.10/24

switches:
  sw1:
    eth1: {to: "r1:eth2", trunk: [10, 20]}
    eth2: {to: "h10:eth1", access: 10}
    eth3: {to: "h20:eth1", access: 20}
```

Notice what's **not** in the plan:

- A host has no VLAN setting. Its VLAN is decided by the **switch port** it's plugged into, exactly like in real life.
- r1 has no VLAN settings either. The trunk on `sw1:eth1` goes `to: r1:eth2` and carries VLANs 10 and 20, so
  `render.py` gives r1 the ports `eth2.10` and `eth2.20`, each with its VLAN's gateway address.

Each fact is written once. That's what keeps the plan the single source of truth.

### What gets generated

For r1, `frr.conf` gains:

```text
interface eth2.10
 description gateway for VLAN 10 (users)
 ip address 10.0.10.1/24
!
interface eth2.20
 description gateway for VLAN 20 (servers)
 ip address 10.0.20.1/24
!
...
 address-family ipv4 unicast
  network 1.1.1.1/32
  network 10.0.10.0/24
  network 10.0.20.0/24
```

FRR sets addresses, but it doesn't create ports or switches. That's Linux's job, so `render.py` also writes a
small script per box. The switch's, `lab/configs/sw1/setup.sh`, in short:

```sh
ip link add br0 type bridge vlan_filtering 1   # a switch that respects VLANs
ip link set eth1 master br0                    # plug eth1 into it
bridge vlan add dev eth1 vid 10                # trunk: carry VLAN 10, tagged
bridge vlan add dev eth1 vid 20                # trunk: carry VLAN 20, tagged
ip link set eth2 master br0
bridge vlan add dev eth2 vid 10 pvid untagged  # access port: VLAN 10, no tags
```

r1's makes the VLAN ports (`ip link add link eth2 name eth2.10 type vlan id 10`), and a host's sets its
address and gateway (`ip route replace default via 10.0.10.1`).

**Why the switch and hosts use the router image:** `frrouting/frr` is a small Linux with the network tools we
need (`ip`, `bridge`, `ping`, `traceroute`). In the topology, `cmd: sleep infinity` stops the router programs
from starting, so each one is just a Linux box. One image means nothing new to download.

## Steps

### 1. Get today's code and start the lab

```bash
git fetch                         # get the latest from GitHub
git switch day-06                 # the repo exactly as it was at the end of Day 6
make up
```

You'll see 4 lines like `Executed command node=sw1 command="sh /setup.sh"`: each box running its setup script.
Run `docker ps`: there are 5 containers now (r1, r2, sw1, h10, h20).

### 2. Look at r1's VLAN ports

```bash
docker exec clab-netlab-r1 vtysh -c "show interface brief"
```

```text
Interface       Status  VRF             Addresses
---------       ------  ---             ---------
eth0            up      default         172.20.20.4/24
eth1            up      default         10.0.12.1/24
eth2            up      default
eth2.10         up      default         10.0.10.1/24
eth2.20         up      default         10.0.20.1/24
lo              up      default         1.1.1.1/32
```

`eth2` itself has no address: it's only the cable. The addresses are on the sub-interfaces, one per VLAN.
(`eth0` is the lab's management port, which Containerlab adds to every box. Ignore it.)

### 3. Look at the switch

```bash
docker exec clab-netlab-sw1 bridge vlan show
```

```text
port              vlan-id
eth1              10
                  20
eth2              10 PVID Egress Untagged
eth3              20 PVID Egress Untagged
```

- `eth1` (to r1) carries VLANs 10 and 20, **tagged**: a trunk.
- `eth2` (to h10) is in VLAN 10 only. `PVID Egress Untagged` means frames come in and go out without tags,
  so h10 never sees a VLAN number: an access port.
- `eth3` (to h20): the same, in VLAN 20.

### 4. Look at a host

```bash
docker exec clab-netlab-h10 ip route
```

```text
default via 10.0.10.1 dev eth1
10.0.10.0/24 dev eth1 proto kernel scope link src 10.0.10.10
```

That's everything a host knows: "my own subnet is right here; for everything else, ask `10.0.10.1`".

### 5. Ping the gateway, then the other VLAN

```bash
docker exec clab-netlab-h10 ping -c 3 10.0.10.1
docker exec clab-netlab-h10 ping -c 3 10.0.20.10
```

```text
64 bytes from 10.0.10.1: seq=0 ttl=64 time=0.094 ms
...
64 bytes from 10.0.20.10: seq=0 ttl=63 time=0.108 ms
```

Look at **ttl**. Each router on the way takes 1 off it. The gateway answers with 64 (no router in between),
h20 with 63: exactly one router (r1) on the way. traceroute shows the same thing as a list:

```bash
docker exec clab-netlab-h10 traceroute -n 10.0.20.10
```

```text
traceroute to 10.0.20.10 (10.0.20.10), 30 hops max, 46 byte packets
 1  10.0.10.1  0.005 ms  0.002 ms  0.002 ms
 2  10.0.20.10  0.002 ms  0.002 ms  0.002 ms
```

Stop 1 is r1's VLAN 10 address, stop 2 is h20. h10 and h20 are plugged into the same switch, but the VLANs
force their traffic up the trunk to r1 and back down.

### 6. r2 reaches the VLANs too (thanks to BGP)

```bash
docker exec clab-netlab-r2 vtysh -c "show ip route"
```

```text
B>* 10.0.10.0/24 [20/0] via 10.0.12.1, eth1, weight 1, 00:00:24
B>* 10.0.20.0/24 [20/0] via 10.0.12.1, eth1, weight 1, 00:00:24
```

r1 announced both VLAN subnets with BGP (`network 10.0.10.0/24` in its `frr.conf`), so r2 learned them.
Nobody typed anything on r2. `docker exec clab-netlab-r2 ping -c 2 10.0.10.10` works.

### 7. Run the tests

```bash
make check   # 19 offline tests (11 from before + 8 new)
make test    # all 41
make down
```

Expected end of `make test`:

```text
tests/test_day06_vlans.py::test_host_reaches_its_gateway[h10] PASSED
tests/test_day06_vlans.py::test_host_reaches_its_gateway[h20] PASSED
tests/test_day06_vlans.py::test_other_vlan_is_reached_through_the_gateway[h10-h20] PASSED
tests/test_day06_vlans.py::test_other_vlan_is_reached_through_the_gateway[h20-h10] PASSED
tests/test_day06_vlans.py::test_r2_learns_each_vlan_over_bgp[10] PASSED
tests/test_day06_vlans.py::test_r2_learns_each_vlan_over_bgp[20] PASSED
tests/test_day06_vlans.py::test_r2_reaches_each_host[h10] PASSED
tests/test_day06_vlans.py::test_r2_reaches_each_host[h20] PASSED
tests/test_day06_vlans_plan.py::test_vlan_numbers_are_1_to_4094 PASSED
...
============================= 41 passed in 24.23s ==============================
```

(That run is from GitHub's machine, on this day's pull request.)

### How the lab tests work

| Test | What it runs | What it checks |
|------|--------------|----------------|
| host reaches its gateway | `ping` from the host | a reply comes back |
| other VLAN through the gateway | `ping`, then `traceroute -n` from the host | the reply comes back, and stop 1 is the host's own gateway |
| r2 learns each VLAN over BGP | `show ip route 10.0.10.0/24 json` on r2 | the route in use is `bgp` |
| r2 reaches each host | `ping` from r2 | a reply comes back |

Every case is built from the plan: add a host or a VLAN to `network.yml` and its tests appear by themselves.

## If this fails

- **`make up` stops with an error from `sh /setup.sh`:** run `make render` (maybe a `setup.sh` is missing or old), then `make up` again.
- **A host can't reach its gateway:** check the switch with `bridge vlan show` (step 3). Is the host's port in the right VLAN?
  Then `docker exec clab-netlab-r1 vtysh -c "show interface brief"`: does `eth2.10` have its address?
- **The other VLAN fails but the gateway works:** check the host's `ip route` (step 4). Without the `default via` line,
  the host doesn't know where to send traffic for other subnets.
- **r2 can't reach a host:** `show bgp ipv4 unicast` on r2 should list `10.0.10.0/24` and `10.0.20.0/24`. If not, check
  the BGP session first (Day 5).

## Try it yourself: break it on purpose

1. **Plug h20 into the wrong VLAN (the most common VLAN mistake).** In `network.yml`, change sw1's `eth3` from
   `access: 20` to `access: 10`. Run `make render`, then `make check`:

   ```text
   AssertionError: h20 (10.0.20.10/24) is plugged into a VLAN 10 port, but VLAN 10 is 10.0.10.0/24: wrong port, or wrong address, so h20 couldn't talk to anything in that VLAN
   ```

   Caught in under 1 second. Now see what the lab does with it: `make up`. Among the output there's an error line:

   ```text
   ERRO Failed to execute command command="sh /setup.sh" node=h20 rc=2 stdout=""
   ```

   h20's setup script tried to use `10.0.10.1` as its gateway, which isn't in h20's subnet, so Linux refused.
   Containerlab carries on anyway, so always read the `make up` output. Then:

   ```bash
   docker exec clab-netlab-sw1 bridge vlan show          # eth3 is now in VLAN 10
   docker exec clab-netlab-h20 ping -c 2 -W 1 10.0.20.1
   ```

   ```text
   2 packets transmitted, 0 packets received, 100% packet loss
   ```

   h20 can't even reach `10.0.20.1`: it's now in VLAN 10, and r1's `10.0.20.1` lives in VLAN 20.
   `make test` (about 3.5 minutes, because the failing lab tests wait their full 60 seconds) ends with:

   ```text
   FAILED tests/test_day06_vlans.py::test_host_reaches_its_gateway[h20] - AssertionError: h20 (10.0.20.10, VLAN 10) cannot reach its gateway 10.0.10.1
   FAILED tests/test_day06_vlans.py::test_r2_reaches_each_host[h20] - AssertionError: r2 cannot reach h20 (10.0.20.10)
   FAILED tests/test_day06_vlans_plan.py::test_every_host_ip_is_inside_its_vlans_subnet - AssertionError: ...
   ============= 3 failed, 36 passed, 1 skipped in 207.76s (0:03:27) ==============
   ```

   The 1 skipped test is the between-VLANs test: with both hosts in VLAN 10, there's no pair in different VLANs left
   to test. A curious detail, if you look at `docker exec clab-netlab-h20 ip neigh`: h20 did get an answer to
   "who has 10.0.20.1?", because Linux answers for any of its own addresses on any port. But r1's ping replies to
   `10.0.20.10` leave through `eth2.20`, into VLAN 20, where h20 no longer is.

2. **Push it and let CI catch it.** On a practice branch, commit the change (after `make render`) and open a pull
   request. The `check` job goes red with the message above, and the `lab` job is skipped.

3. **A VLAN number that can't exist.** Change VLAN `20` to `5000` (in `vlans` and in both switch ports), `make render`,
   `make check`:

   ```text
   AssertionError: VLAN 5000: a VLAN number must be a whole number from 1 to 4094
   ```

   The tag has 12 bits, so 4095 is the highest number it can hold, and 0 and 4095 are reserved.

Put everything back with `git restore network.yml lab/configs` and `make down`.

**Extra challenge:** add a third host. Add `h11` with `ip: 10.0.10.11/24` under `hosts`, a port
`eth4: {to: "h11:eth1", access: 10}` under sw1, a node `h11` in `lab/topology.clab.yml` (copy h10's, with h11 in the
paths) and the cable `["sw1:eth4", "h11:eth1"]`. `make up`, then `docker exec clab-netlab-h10 traceroute -n 10.0.10.11`.
How many stops are there, and why? (Answer: 1. h11 is in the same VLAN and subnet as h10, so the switch delivers it
directly and no router is involved. `make test` also grows by 4 lab tests, with no test code changed.)

## Check questions

1. What's the difference between a switch and a router?
2. h10 and h20 are on the same switch. Why does traffic between them go through r1?
3. What's the difference between an access port and a trunk?
4. Why does r1 have `eth2.10` and `eth2.20` instead of two cables to the switch?
5. h20's ping replies to h10 have `ttl=63`, the gateway's have `ttl=64`. What does the difference tell you?
6. Where in `network.yml` does it say which VLAN h20 is in?
7. How did r2 learn `10.0.10.0/24` without anyone configuring r2?

<details>
<summary>Answers</summary>

1. A switch connects devices inside one network (using MAC addresses). A router connects different networks (using IP addresses).
2. They're in different VLANs, which act like separate switches. Traffic between VLANs must be routed, and r1 is the gateway.
3. An access port is in one VLAN, for a host, with no tags. A trunk carries several VLANs on one cable, each frame tagged with its VLAN number.
4. A trunk carries both VLANs on one cable, and the sub-interfaces split them apart again by tag ("router on a stick").
   It saves ports and cables: 100 VLANs would still need only one.
5. There's one router (r1) between h10 and h20. Each router takes 1 off the ttl.
6. Nowhere under `hosts`. It's the switch port: sw1's `eth3` is `access: 20` and goes `to: h20:eth1`.
7. r1 announces both VLAN subnets with BGP (`network 10.0.10.0/24` in its generated `frr.conf`), and r2 is its BGP neighbor (Day 5).

</details>

## How Day 6 was saved in Git

Branch `day-06`, small commits, one pull request:

```text
feat(plan): add VLANs 10 and 20, two hosts and switch sw1
feat(render): generate VLAN gateways and setup scripts for the switch and hosts
chore(lab): add switch sw1 and hosts h10, h20, and regenerate configs
test: check VLANs offline and host-to-gateway, between-VLAN and BGP reachability in the lab
docs: add Day 6 lesson and update README, glossary, CHANGELOG and PLAN
```

VLAN ports and Linux bridges with VLANs can't run in the sandbox where this course is written, so Day 6 was tested
on GitHub's machines only: first the good plan on a practice branch, then the wrong-VLAN break, then this pull request.

**Homework:** after Day 6 is merged, tag it:
`git tag -a day-06-done -m "Day 6: VLANs"` then `git push origin day-06-done`.

## Next: Day 7

The network is complete. Day 7 steps back: a **diagram** of the whole lab in the README (drawn from text, so it lives in
Git too), a finished start-to-end guide, and a tidy-up of everything you've built, so the repo reads well to someone
seeing it for the first time, like a hiring manager.
