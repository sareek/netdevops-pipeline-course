# Start to end: from a fresh clone to a merged change

**Time:** about 30 minutes, after [setup](setup.md) · One page, everything the course built, in order.

The [lessons](lessons) explain *why* each piece exists, one day at a time. This guide is the short version:
what to type, and what you should see. Use it to check your setup, to show the project to someone, or as
a reminder later.

## 1. Get the code and the Python packages

```bash
git clone https://github.com/sareek/netdevops-pipeline-course.git
cd netdevops-pipeline-course
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Your prompt starts with `(.venv)`. In every new terminal, run `source .venv/bin/activate` again.

## 2. Check the plan (no lab needed)

```bash
make check
```

```text
all 6 generated files match network.yml
...
======================= 23 passed, 22 deselected in 0.20s =======================
```

`make check` runs every test that doesn't need the lab: the plan (`network.yml`) is valid, the generated
files on disk match it, and the docs and diagram are up to date. `deselected` are the lab tests, skipped here.

## 3. Start the lab

```bash
make up
```

This writes the configs from the plan (`make render`) and starts 5 containers: routers r1 and r2,
switch sw1, and hosts h10 and h20. Near the end you'll see one line per box that runs a setup script:

```text
INFO Executed command node=sw1 command="sh /setup.sh" stdout=""
```

Check that all 5 are up:

```bash
docker ps --format '{{.Names}}'
```

```text
clab-netlab-r1
clab-netlab-r2
clab-netlab-sw1
clab-netlab-h10
clab-netlab-h20
```

(The order can differ.)

## 4. Run every test

```bash
make test
```

```text
...
============================= 45 passed in 24.65s ==============================
```

If something fails, the `FAILED` line says what and where. The lesson for that part has an
"If this fails" section: ping (Day 1), plan (Day 2), OSPF (Day 4), BGP (Day 5), VLANs (Day 6).

## 5. Look around (optional, 5 minutes)

| What | Command | Lesson |
|------|---------|--------|
| r1's ports and addresses | `docker exec clab-netlab-r1 vtysh -c "show interface brief"` | Day 1, Day 6 |
| r1's routing table | `docker exec clab-netlab-r1 vtysh -c "show ip route"` | Day 4, Day 5 |
| BGP session | `docker exec clab-netlab-r1 vtysh -c "show bgp summary"` | Day 5 |
| The switch's VLANs | `docker exec clab-netlab-sw1 bridge vlan show` | Day 6 |
| A host's way to another VLAN | `docker exec clab-netlab-h10 traceroute -n 10.0.20.10` | Day 6 |

## 6. Make a change the safe way: a pull request

This is how every change gets into the repo. The example adds a second host to VLAN 10.

1. **Make a branch:** `git switch -c add-h11`
2. **Change the plan.** In `network.yml`, under `hosts`, add:

   ```yaml
     h11:
       ip: 10.0.10.11/24
   ```

   and under `switches:` → `sw1:`, add a port:

   ```yaml
       eth4: {to: "h11:eth1", access: 10}
   ```

3. **Add the box and the cable to the lab** in `lab/topology.clab.yml`: copy the `h10:` node, rename it
   `h11` (in the name and the `setup.sh` path), and add the cable `- endpoints: ["sw1:eth4", "h11:eth1"]`.
4. **Generate and check:** `make render`, then `make check`. If you forgot step 3, the topology test says so.
5. **Try it:** `make up` (it rebuilds the lab, now with h11), then `make test`. The test count grows by 4 by itself:
   h11's gateway, h11 to h20 and back, and r2 to h11. No test code changed.
6. **Save and send:**

   ```bash
   git add .
   git commit -m "feat(plan): add host h11 in VLAN 10"
   git push -u origin add-h11
   ```

7. **Open the pull request** on GitHub: **Compare & pull request**, then **Create pull request**.
8. **Read the checks** at the bottom of the pull request. Both must be green:

   ```text
   ✓ CI / Check the plan (no routers)            Successful in 10s
   ✓ CI / Start the routers and test them        Successful in 41s
   ```

   A red X means the change broke something: click **Details**, read the `FAILED` line, fix it on the same
   branch and push again. GitHub tests the new commit by itself.
9. **Merge** when it's green: **Merge pull request**. Then, on your computer: `git switch main` and `git pull`.

To try this without changing the real course, do it in your own copy: on GitHub, click **Fork**, and
clone your fork instead in step 1. A fork starts with its workflows switched off: open your fork's **Actions**
tab once and click the green button to turn them on, or the pull request won't be tested.

## 7. Stop the lab

```bash
make down
```

Everything the lab made is deleted. `make up` builds it again from the plan in about 20 seconds.

## Where each piece was built

| Piece | File | Lesson |
|-------|------|--------|
| The lab (routers, cables) | `lab/topology.clab.yml` | [Day 1](lessons/day-01.md) |
| The plan and the generated configs | `network.yml`, `templates/`, `scripts/render.py` | [Day 2](lessons/day-02.md) |
| Tests on every pull request (CI) | `.github/workflows/ci.yml` | [Day 3](lessons/day-03.md) |
| OSPF | `templates/frr.conf.j2`, `tests/test_day04_*` | [Day 4](lessons/day-04.md) |
| BGP | `templates/frr.conf.j2`, `tests/test_day05_*` | [Day 5](lessons/day-05.md) |
| Switch, hosts, VLANs | `templates/*-setup.sh.j2`, `tests/test_day06_*` | [Day 6](lessons/day-06.md) |
| Diagram, this guide, docs tests | `README.md`, `docs/guide.md`, `tests/test_day07_docs.py` | [Day 7](lessons/day-07.md) |
