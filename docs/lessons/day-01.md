# Day 1: Two routers that can ping each other, plus one test

**Time:** about 45 minutes · **Before you start:** finish [setup](../setup.md)

## Goal

By the end of today you'll have:

- 2 practice routers, **r1** and **r2**, running on your computer.
- 1 virtual cable between them.
- 1 automatic test that proves r1 can reach r2 and r2 can reach r1.

```text
   r1                                         r2
 [ eth1 ] 10.0.12.1/24 ------------- 10.0.12.2/24 [ eth1 ]
 lo: 1.1.1.1                                lo: 2.2.2.2
```

## Why this matters

Every later day builds on this. Before you can test "is BGP up?" you need routers you can
create and delete in seconds, and a way to check them automatically. Real network teams do the same:
they build a copy of their network out of virtual routers and try every change there first.

## New words

- **Router:** moves traffic between networks. Ours run **FRRouting (FRR)**, free router software
  that behaves much like a Cisco or Juniper router.
- **Interface:** a port on the router. `eth1` is the port our cable plugs into.
- **IP address and /24:** `10.0.12.1/24` means "my address is 10.0.12.1, and everyone from
  10.0.12.1 to 10.0.12.254 is on my local network". r1 is `.1`, r2 is `.2`, same `/24`,
  so they can talk directly with no extra routing.
- **Loopback:** `lo`, a virtual port that never goes down. We give r1 `1.1.1.1` and r2 `2.2.2.2`
  as their "name tags". On Day 4 OSPF will use them.
- **Container:** a sealed-off box that runs one program. Each router is one container.
- **Topology file:** a YAML file that lists the routers and cables. Containerlab reads it and builds the lab.
- **Test:** a small Python program that checks one thing and prints PASSED or FAILED.

All terms are also in the [glossary](../glossary.md).

## What's in the files

| File | What it does |
|------|--------------|
| `lab/topology.clab.yml` | 2 routers (`r1`, `r2`) using the image `frrouting/frr:v8.4.1`, and 1 link: `r1:eth1` to `r2:eth1`. The `binds` lines copy each router's config files into the container. |
| `lab/configs/r1/frr.conf` | r1's settings: `eth1` gets `10.0.12.1/24`, `lo` gets `1.1.1.1/32`. |
| `lab/configs/r2/frr.conf` | r2's settings: `eth1` gets `10.0.12.2/24`, `lo` gets `2.2.2.2/32`. |
| `lab/configs/*/daemons` | Which FRR programs start. Today only `zebra=yes` (zebra owns interfaces and IP addresses). |
| `lab/configs/vtysh.conf` | Tells the router CLI to use one combined config file. |
| `tests/conftest.py` | A helper that runs a command inside a router with `docker exec`. |
| `tests/test_day01_ping.py` | The test: r1 pings `10.0.12.2`, r2 pings `10.0.12.1`. |
| `Makefile` | Short commands: `make up`, `make test`, `make down`. |

Open `lab/configs/r1/frr.conf` now and read it. It's 13 lines, and the two that matter are:

```text
interface eth1
 ip address 10.0.12.1/24
```

## Steps

Run these in the course folder (with `(.venv)` showing in your prompt).

### 1. Start the lab

```bash
git switch day-01   # the repo exactly as it was at the end of Day 1
make up
```

This runs `sudo containerlab deploy -t lab/topology.clab.yml --reconfigure`. Containerlab:

1. Starts 2 containers called `clab-netlab-r1` and `clab-netlab-r2`.
2. Creates the virtual cable between their `eth1` ports.
3. Prints a table. You should see both routers with **State** `running`.

`--reconfigure` means "if an old copy of this lab exists, delete it and start fresh".

**If this fails:**

- `permission denied ... docker.sock`: you skipped the `usermod` step or didn't open a new terminal. See setup step 2.
- `image not found`: run `docker pull frrouting/frr:v8.4.1`.
- `containerlab: command not found`: redo setup step 3.

### 2. Look inside a router

```bash
docker exec -it clab-netlab-r1 vtysh
```

`docker exec -it` opens a command line inside the container. `vtysh` is the router's own CLI.
Your prompt changes to `r1#`. Type:

```text
show interface brief
```

You should see:

```text
Interface       Status  VRF             Addresses
---------       ------  ---             ---------
eth1            up      default         10.0.12.1/24
lo              up      default         1.1.1.1/32
```

Now ping r2 by hand:

```text
exit
```

```bash
docker exec clab-netlab-r1 ping -c 3 10.0.12.2
```

`-c 3` means "send 3 pings". You should see 3 lines starting `64 bytes from 10.0.12.2` and
`3 packets transmitted, 3 packets received, 0% packet loss`.

### 3. Run the test

```bash
make test
```

This runs `python3 -m pytest -v tests`. pytest finds every file named `test_*.py` and runs each
function named `test_*`. Expected output:

```text
tests/test_day01_ping.py::test_ping[r1-10.0.12.2] PASSED                 [ 50%]
tests/test_day01_ping.py::test_ping[r2-10.0.12.1] PASSED                 [100%]
============================== 2 passed in 4.12s ===============================
```

Why 2 tests from 1 function? `@pytest.mark.parametrize` runs `test_ping` once for each line in `CASES`:

```python
CASES = [
    ("r1", "10.0.12.2"),  # r1 pings r2
    ("r2", "10.0.12.1"),  # r2 pings r1
]
```

To check a new address tomorrow, you add one line to `CASES`. No new code.

The test also **waits** before it judges. A router that has just started can take a few seconds
before it answers, so the test sends 1 ping up to 10 times, 2 seconds apart, and only then runs the
real 3-ping check:

```python
for _ in range(WAIT_ATTEMPTS):          # up to 10 tries
    if router(source).run("ping", "-c", "1", "-W", "1", target_ip).returncode == 0:
        break                            # got an answer, stop waiting
    time.sleep(WAIT_SECONDS)             # wait 2 seconds, try again
```

> **A real lesson from building this course:** the first version of this test had no wait. It
> passed on my machine, then failed on GitHub's machine because the test started about 2 seconds
> after the routers did, before they were ready. Ten seconds later the same ping worked. Tests that
> fail for timing reasons are called **flaky**, and the fix is always the same: wait for "ready",
> with a time limit. You can see the fix in the commit `fix(test): wait for the link before judging the ping`.

The key line in the test is:

```python
assert result.returncode == 0
```

`ping` finishes with exit code `0` when replies came back and `1` when none did. `assert` says
"this must be true, otherwise fail the test and print my message".

**If this fails:**

- `No such container: clab-netlab-r1`: the lab isn't running. Run `make up` first.
- `ModuleNotFoundError: No module named 'pytest'`: run `source .venv/bin/activate`, then `pip install -r requirements.txt`.

### 4. Stop the lab

```bash
make down
```

This deletes both containers and the cable. Your config files stay, so `make up` brings back the
exact same lab in about 20 seconds. That's the point: the files are the network.

## Try it yourself: break it on purpose

The test is only useful if it catches mistakes. Let's make the 2 AM typo.

1. Open `lab/configs/r2/frr.conf` and change `10.0.12.2/24` to `10.0.13.2/24`
   (r2 is now on a different network from r1).
2. Run `make up` and then `make test`. You should see:

   ```text
   E       AssertionError: r1 cannot reach 10.0.12.2.
   E       AssertionError: r2 cannot reach 10.0.12.1.
   ========================= 2 failed in 68.73s (0:01:08) =========================
   ```

   It takes about a minute because the test patiently waits about 30 seconds per router before giving up.

   Both directions fail: r1 has no one at `.12.2` any more, and r2 doesn't think `10.0.12.1` is on
   its local network.
3. Put it back to `10.0.12.2/24`, run `make up` and `make test`, and you're green again.
4. Undo any leftover edits with `git restore lab/configs/r2/frr.conf` (Git puts the file back
   exactly as it was in the last commit).

**Extra challenge:** add a third case to `CASES` so r1 also pings itself at `10.0.12.1`. Run
`make test` and you should get `3 passed`.

## Check questions

1. Which file says that r1 and r2 are connected by a cable?
2. r1 is `10.0.12.1/24`. Would `10.0.12.200` be on the same local network? What about `10.0.21.2`?
3. What does an exit code of `0` mean?
4. You add `("r1", "1.1.1.1")` to `CASES`. How many tests run now?
5. Why do we test on containers instead of on the real routers?
6. Why does the test try a single ping several times before the real check?

<details>
<summary>Answers</summary>

1. `lab/topology.clab.yml`, in the `links` section: `["r1:eth1", "r2:eth1"]`.
2. `10.0.12.200`: yes, `/24` covers `10.0.12.1` to `10.0.12.254`. `10.0.21.2`: no, the third number is different.
3. The command succeeded. For `ping`, it means at least one reply came back.
4. 3 tests: one per line in `CASES`.
5. Mistakes on containers cost nothing: you delete them and start again in seconds. Mistakes on real routers cut people off.
6. Routers need a few seconds after starting before they answer. Without the wait, the test could fail even though nothing is wrong (a "flaky" test).

</details>

## How Day 1 was saved in Git

This is the workflow you'll copy for every change. Today's commands were:

```bash
git switch -c day-01                       # 1. make a branch for today's work
git add lab/                               # 2. pick the files for one commit
git commit -m "feat(lab): add two-router Containerlab topology with FRR configs"
git add tests/ requirements.txt
git commit -m "test: add ping test between r1 and r2"
# ...a few more small commits...
git push -u origin day-01                  # 3. send the branch to GitHub
# 4. open a pull request on GitHub: day-01 -> main, with a description
# 5. merge it: GitHub's "Merge pull request" button, or locally:
git switch main
git merge --no-ff day-01                   # --no-ff keeps a "merge" commit that marks the day
git push origin main
```

You can read the real pull request for today, with its before/after description and how it was
tested, in the repo's **Pull requests** tab (closed): "Day 1: two routers that ping each other, plus a test".

**Your homework: add a tag.** A **tag** is a permanent bookmark on one commit. Real projects tag
every release (`v1.0`, `v1.1`). Tag the end of Day 1 yourself:

```bash
git switch main
git pull
git tag -a day-01-done -m "Day 1: two routers and a ping test"   # -a = annotated tag, with a message
git push origin day-01-done
git tag                                                           # lists your tags
```

On GitHub, the tag now shows under **Tags**. From now on `git checkout day-01-done` takes you back to
this exact point, even years later.

**Commit message style:** `type(area): what changed`. Types used in this course:

- `feat`: new ability (a new router, a new protocol).
- `test`: new or changed tests.
- `docs`: lessons, README, glossary.
- `chore`: housekeeping (Makefile, .gitignore).
- `fix`: something that was broken.

See all of today's commits with `git log --oneline --graph`: they are the ones drawn under "Merge pull request #1".

## Next: Day 2

Right now the IP addresses are typed by hand into two separate files. With 50 routers that's 50 files
to edit, and 50 chances for a typo. On Day 2 you'll write **one plan file** (`network.yml`) that says
"r1 eth1 is 10.0.12.1/24", and a small Python script with a **Jinja2 template** that writes every
`frr.conf` for you.
