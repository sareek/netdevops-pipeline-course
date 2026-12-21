# Glossary

Every term the course uses, in plain English, with an example where it helps.
Terms are added as each day introduces them.

| Term | Meaning | Example |
|------|---------|---------|
| **Router** | A device that moves traffic between networks. It looks at where a packet is going and sends it out the right port. | Your home Wi-Fi box is a router between your house and the internet. |
| **Interface** | One network port on a router or computer. | `eth1` is port 1 on our routers. |
| **Loopback (lo)** | A virtual interface that is always up, used as the router's "name tag" address. | r1's loopback is `1.1.1.1/32`. |
| **IP address** | The address of an interface, four numbers from 0 to 255. | `10.0.12.1` |
| **Subnet / prefix (/24)** | How many addresses share the same network. `/24` means the first 3 numbers are the network and the last number is the device, so `10.0.12.0/24` holds `10.0.12.1` to `10.0.12.254`. | r1 (`10.0.12.1`) and r2 (`10.0.12.2`) are both in `10.0.12.0/24`, so they can talk directly. |
| **Ping** | A tiny "are you there?" message. If the other side answers, the path works. | `ping 10.0.12.2` |
| **Container** | A small sealed-off box that runs one program with its own network ports, sharing the computer's operating system. Much lighter than a virtual machine. | Each router in our lab is one container. |
| **Docker** | The program that downloads and runs containers. | `docker ps` lists running containers. |
| **Image** | The template a container starts from, like an installer. | `frrouting/frr:v8.4.1` |
| **Containerlab** | A tool that builds a whole practice network from one file listing the routers and cables. | `containerlab deploy -t lab/topology.clab.yml` |
| **Topology** | The map of a network: which devices exist and how they're connected. | 2 routers, 1 cable. |
| **FRRouting (FRR)** | Free, open-source router software that speaks BGP and OSPF. Used in real data centers. | Our routers run FRR 8.4.1. |
| **Daemon** | A program that runs in the background. FRR has one daemon per job. | `zebra` handles interfaces, `ospfd` runs OSPF, `bgpd` runs BGP. |
| **frr.conf** | The router's configuration file: its settings, in router language. | `ip address 10.0.12.1/24` |
| **vtysh** | FRR's command line, very close to the Cisco CLI. | `vtysh -c "show interface brief"` |
| **YAML** | A plain-text format for settings, using indentation and `key: value` lines. Easy for people and programs to read. | `name: netlab` |
| **Source of truth** | The one file that's always right; everything else is generated from it. | `network.yml` (Day 2). |
| **Template** | A file with blanks to fill in. | `hostname {{ name }}` in `templates/frr.conf.j2`. |
| **Jinja2** | The Python tool that fills templates. `{{ x }}` is a blank, `{% for %}` repeats a block. | `{% for ifname, intf in router.interfaces.items() %}` |
| **Render** | Fill in a template to get the final text. | `make render` writes both `frr.conf` files. |
| **Dictionary** | How Python holds YAML data: labels with values, which can hold more labels. | `{"r1": {"loopback": "1.1.1.1/32"}}` |
| **Offline test** | A test that only reads files and needs no routers, so it takes about 1 second. | `make check` |
| **Marker (pytest label)** | A label on a test so you can run or skip a group. | `@pytest.mark.lab` on the ping test. |
| **Test** | A small program that checks one thing and says PASSED or FAILED. | "r1 can ping r2". |
| **pytest** | The Python tool that finds and runs tests. | `python3 -m pytest -v tests` |
| **Assertion** | The line in a test that states what must be true. If it isn't, the test fails. | `assert result.returncode == 0` |
| **Exit code (return code)** | A number every command gives back when it finishes. `0` means success, anything else means a problem. | `ping` returns `0` when replies came back. |
| **Flaky test** | A test that sometimes passes and sometimes fails with no change, usually because it checks too early. Fixed by waiting for "ready" with a time limit. | Our ping test waits up to about 30 seconds. |
| **Makefile / make** | A file of short names for long commands. | `make test` |
| **Git** | Saves every version of your files and who changed what. | `git log` shows the history. |
| **Repository (repo)** | A project folder tracked by Git, often also stored on GitHub. | This course. |
| **Commit** | One saved snapshot of changes, with a message saying what and why. | `feat(lab): add two-router topology` |
| **Branch** | A separate line of work. You change things on a branch without touching `main` until it's ready. | `day-01` |
| **main** | The main branch: the approved, working version. | |
| **Pull request (PR)** | A request to merge a branch into `main`. Others (and automatic tests) can review it first. | "Day 1: two routers that ping each other" |
| **Merge** | Bringing a branch's commits into `main`. | |
| **Tag** | A permanent label on one commit, like a bookmark. | `day-01` |
| **CHANGELOG** | A file listing what changed in each version, newest first. | `CHANGELOG.md` |
| **CI (Continuous Integration)** | Automatically testing every change as soon as it's proposed. | Every pull request runs `make check` and `make test` on GitHub. |
| **GitHub Actions** | GitHub's free robot that runs commands (like our tests) on its own machines. | Runs `.github/workflows/ci.yml`. |
| **Workflow** | One recipe for GitHub Actions, a YAML file in `.github/workflows/`. | `ci.yml` |
| **Trigger** | What starts a workflow, written under `on:`. | `pull_request`, `push` to `main` |
| **Runner** | The fresh computer GitHub lends for one workflow run, wiped afterwards. | `runs-on: ubuntu-24.04` |
| **Job** | A group of steps that runs on one runner. | `check` and `lab` |
| **Step** | One command (`run:`) or ready-made action (`uses:`) inside a job. Steps run in order. | `run: make check` |
| **Action** | A ready-made step someone else wrote, used with `uses:`. | `actions/checkout@v4` downloads the code. |
| **needs** | Makes a job wait for another job and start only if it passed. | `lab` has `needs: check`. |
| **Status check** | The green check or red X a workflow puts on a pull request. | `✓ CI / Check the plan (no routers)` |
| **Badge** | A small picture in the README showing whether `main` currently passes CI. | The "CI passing" badge at the top. |
| **Log** | The full text output of a step, kept on GitHub to read why something failed. | Click **Details** on a red check. |
| **Route** | One line in a router's table: where to send traffic for one destination. | "To reach 2.2.2.2/32, send to 10.0.12.2 out of eth1." |
| **Routing table** | A router's list of routes. | `show ip route` |
| **Connected route** | A route the router knows because it's plugged into that subnet. Marked `C`. | `C>* 10.0.12.0/24 is directly connected, eth1` |
| **Static route** | A route a person types in by hand. | `ip route 2.2.2.2/32 10.0.12.2` |
| **Routing protocol** | Routers talking to each other to share routes automatically. | OSPF, BGP |
| **OSPF** | Open Shortest Path First: a routing protocol used inside one network. Marked `O` in the routing table. | Day 4 |
| **Router ID** | The name a router uses in OSPF or BGP, written like an IP address. We use the loopback. | r1 is `1.1.1.1` |
| **Hello** | A small "I'm here" message OSPF sends out of each port (every 10 seconds) to find neighbors. | |
| **OSPF neighbor** | A router on the other end of a cable that also runs OSPF and agrees on the settings. | r1's neighbor is `2.2.2.2`. |
| **Full** | The OSPF neighbor state that means both routers have swapped their maps of the network. | `Full/-` |
| **OSPF area** | A group of routers that share one map. Both ends of a cable must be in the same area. | Area `0` |
| **Point-to-point** | An OSPF setting for a cable with exactly 2 routers, so they become Full faster. | `ip ospf network point-to-point` |
| **JSON** | A text format programs read easily, with labels and values. FRR prints any `show` command as JSON when you add `json`. | `show ip ospf neighbor json` |
| **BGP** | Border Gateway Protocol: the routing protocol between different networks, used all over the internet. Marked `B` in the routing table. | Day 5 |
| **AS (Autonomous System)** | One network run by one organization, like a company or an internet provider. | r1 plays AS 65001. |
| **ASN** | AS number: the number that names an AS. 64512 to 65534 are private, like `10.x.x.x` addresses. | `asn: 65001` in `network.yml` |
| **eBGP** | BGP between two different ASes. | r1 (65001) and r2 (65002) |
| **iBGP** | BGP between two routers in the same AS. Its routes have distance 200. | Same ASN on both ends |
| **BGP neighbor (peer)** | The router at the other end of a BGP session, set by its IP and its ASN. | `neighbor 10.0.12.2 remote-as 65002` |
| **Established** | The BGP session state that means it's up and swapping routes. | `show bgp summary` shows a number in `State/PfxRcd` |
| **Announce (advertise)** | Tell your neighbors "I have this address range". | `network 1.1.1.1/32` |
| **Prefix** | An address range with its length. | `2.2.2.2/32`, `10.0.12.0/24` |
| **AS path** | The list of ASes a BGP route passed through. Shorter is preferred. | `65002` |
| **Administrative distance** | How much a router trusts each source of routes. Lower wins. Connected 0, eBGP 20, OSPF 110, iBGP 200. | `[20/0]` beats `[110/10]` |
| **Policy** | Rules that say which routes to accept from, or send to, a neighbor. FRR wants one for every eBGP neighbor unless you switch that off. | `no bgp ebgp-requires-policy` |
| **Switch** | A box that connects devices inside one network, using MAC addresses. Routers connect different networks. | `sw1` (Day 6) |
| **Host** | Any computer at the edge of the network: a laptop, server or printer. | `h10`, `h20` |
| **MAC address** | The hardware address of a network port. Switches work with these. | `aa:c1:ab:4c:76:58` |
| **Frame** | One message on a cable, with source and destination MAC addresses. | |
| **Broadcast** | A frame sent to everyone in the network. | "Who has 10.0.10.1?" |
| **VLAN** | Virtual LAN: a separate group inside a switch, numbered 1 to 4094. Different VLANs can't talk directly. | VLAN 10 "users" |
| **Access port** | A switch port in one VLAN, for a host. No tags. | `access: 10` |
| **Trunk** | A switch port that carries several VLANs on one cable, each frame tagged with its VLAN number. | `trunk: [10, 20]` |
| **802.1Q (dot1q)** | The standard for VLAN tags. | `vlan protocol 802.1Q id 10` |
| **Sub-interface** | A virtual port on top of a real one, for one VLAN. | `eth2.10` |
| **Gateway (default gateway)** | The router address a host sends everything to that isn't in its own subnet. | `default via 10.0.10.1` |
| **Router on a stick** | One router port (a trunk) with a sub-interface per VLAN, routing between the VLANs. | r1's `eth2` |
| **traceroute** | A command that lists each router on the way to an address. | `traceroute -n 10.0.20.10` |
| **TTL** | Time to live: a counter in every packet that each router lowers by 1. | `ttl=63` = one router on the way |
| **Bridge** | Linux's built-in switch. With `vlan_filtering 1` it respects VLANs. | `br0` in `sw1` |
| **Markdown** | The simple text format of `.md` files. GitHub shows it formatted. | `# Title`, `**bold**` |
| **README** | The file GitHub shows on a repo's front page. | `README.md` |
| **Mermaid** | A way to draw diagrams from text. GitHub draws `mermaid` code blocks as pictures. | The lab diagram in the README (Day 7) |
| **Diagram as code** | A diagram written as text, so it's kept in Git and can be checked by tests. | |
| **Docs as code** | Docs kept in the repo, changed through pull requests, and checked by tests. | `tests/test_day07_docs.py` |
| **Relative link** | A link to another file in the repo instead of a web address. | `[setup](docs/setup.md)` |
| **Broken link** | A link to a file or page that doesn't exist. | |
| **Regular expression (regex)** | A pattern for finding text. | `\d+` finds numbers |
| **Snapshot branch** | A branch kept as a record of the repo at one moment. | `day-04` |
| **Fork** | Your own copy of someone else's GitHub repo. | |
| **Red X / green check** | GitHub's mark on a commit or pull request: a check failed, or every check passed. | Demo 2 is a red X (Day 8) |
| **Failure message** | The text after `AssertionError:` in a failing test. Good ones say what's wrong, where, and the likely cause. | |
| **Root cause** | The real reason something failed, not just the first thing you notice. | "No BGP policy", not "r2 can't reach h10" |
| **Fix forward** | Fix a mistake with a new commit on the same branch. CI tests the new commit by itself. | Demo 1's second commit |
| **Hardening** | Changes that make a system safer. Still needs testing. | Turning FRR's eBGP safety net back on |
| **Route policy (route-map)** | Rules for which routes a router accepts from, or sends to, a neighbor. | `route-map ALLOW-ALL permit 10` |
| **Branch protection** | Repo settings that put rules on a branch, like "merge only through a pull request with green checks". | Settings, Branches |
| **Required status check** | A check that must pass before GitHub allows a merge. | `Start the routers and test them` |
| **Base branch** | The branch a pull request wants to merge into. | The demos aim at `day-08` |
